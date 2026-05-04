# auth_service.py — Hilfsfunktionen für Authentifizierung
#
# Passwort-Hashing: bcrypt — absichtlich langsam, erschwert Brute-Force.
# Salts werden automatisch generiert und im Hash gespeichert.
#
# JWT (JSON Web Token):
# Der Server speichert keine Sessions. Das Token enthält selbst die
# User-ID und das Ablaufdatum (exp) — signiert mit dem SECRET_KEY.
# Beide Backend-Instanzen kennen denselben Key → jede kann jedes Token
# validieren, ohne die andere zu fragen.

from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User

# CryptContext mit bcrypt — bcrypt nutzt automatisch Salts
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Vergleicht Klartext-Passwort mit dem gespeicherten bcrypt-Hash
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    # Hasht ein Passwort mit bcrypt (inkl. automatischem Salt)
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    # Erstellt ein JWT mit Ablaufzeit.
    # Struktur: Header.Payload.Signature (Base64Url-kodiert, durch Punkte getrennt)
    # Payload enthält "sub" (User-ID) und "exp" (Ablaufzeitpunkt in Unix-Zeit)
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    # Signiert mit HMAC-SHA-256 und dem SECRET_KEY
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    # Sucht einen Benutzer anhand des Usernames in der DB
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    # Sucht einen Benutzer anhand der E-Mail-Adresse in der DB
    return db.query(User).filter(User.email == email).first()


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    # Prüft Username + Passwort. Gibt den User zurück oder None bei Fehler.
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user
