# auth_service.py — Hilfsfunktionen für Authentifizierung
#
# Passwort-Hashing: bcrypt — absichtlich langsam, erschwert Brute-Force.
# Salts werden automatisch generiert und im Hash gespeichert.
#
# Access-Token (JWT): kurzlebig (15 Min), stateless, signiert.
# Refresh-Token: langlebig (7 Tage), serverseitig gespeichert (als Hash).
# Bei jeder Nutzung wird der Refresh-Token rotiert — der alte wird ungültig
# und ein neuer ausgestellt. Wird ein bereits revozierter Token nochmals
# verwendet, werden alle Tokens des Users gesperrt (Reuse-Detection).

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User
from app.models.refresh_token import RefreshToken

# CryptContext mit bcrypt — bcrypt nutzt automatisch Salts
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    # JWT mit kurzem TTL — Payload enthält "sub" (User-ID) und "exp"
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def _hash_token(raw: str) -> str:
    # SHA-256 des Roh-Tokens — für Datenbankvergleich ohne Klartext zu speichern
    return hashlib.sha256(raw.encode()).hexdigest()


def create_refresh_token(db: Session, user_id: int) -> str:
    # Erzeugt einen kryptographisch sicheren Zufalls-Token, speichert nur den Hash.
    raw = secrets.token_urlsafe(32)
    db_token = RefreshToken(
        token_hash=_hash_token(raw),
        user_id=user_id,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(db_token)
    db.commit()
    return raw


def rotate_refresh_token(db: Session, raw: str) -> Optional[tuple[str, int]]:
    """Validiert, widerruft den alten Token und stellt ein neues Paar aus.

    Gibt (neuer_raw_refresh_token, user_id) zurück oder None bei Fehler.
    Bei Wiederverwendung eines revokierten Tokens werden alle Tokens des
    Users gesperrt (Token-Family-Invalidierung).
    """
    token_hash = _hash_token(raw)
    db_token = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()

    if db_token is None:
        return None

    if db_token.revoked:
        # Möglicher Replay-Angriff: komplette Family für diesen User sperren
        db.query(RefreshToken).filter(RefreshToken.user_id == db_token.user_id).update(
            {"revoked": True}
        )
        db.commit()
        return None

    now = datetime.now(timezone.utc)
    expires = db_token.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < now:
        return None

    # Rotation: alten Token sperren, neuen ausstellen
    db_token.revoked = True
    db.commit()
    new_raw = create_refresh_token(db, db_token.user_id)
    return new_raw, db_token.user_id


def revoke_refresh_token(db: Session, raw: str) -> bool:
    """Sperrt einen Refresh-Token (Logout). Gibt True zurück wenn gefunden."""
    token_hash = _hash_token(raw)
    db_token = db.query(RefreshToken).filter(
        RefreshToken.token_hash == token_hash,
        RefreshToken.revoked == False,  # noqa: E712
    ).first()
    if not db_token:
        return False
    db_token.revoked = True
    db.commit()
    return True


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user
