# deps.py — Wiederverwendbare FastAPI-Dependencies
#
# get_current_user() prüft den JWT-Token bei jeder geschützten Anfrage:
#   1. Client schickt "Authorization: Bearer <token>" im HTTP-Header
#   2. Server dekodiert das Token mit dem SECRET_KEY
#   3. Server liest die User-ID aus dem "sub"-Feld des Payloads
#   4. Server lädt den User aus der DB und gibt ihn zurück

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.database import get_db
from app.models.user import User

# OAuth2PasswordBearer liest den Bearer-Token automatisch aus dem Authorization-Header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    # Fehlermeldung für ungültige oder fehlende Tokens
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},  # Standard-Header laut HTTP-Spec
    )
    try:
        # Token dekodieren und Signatur prüfen
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        # "sub" enthält die User-ID (als String gespeichert)
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception
        user_id: int = int(user_id_str)
    except JWTError:
        # Token ungültig (falscher Key, abgelaufen, manipuliert)
        raise credentials_exception

    # User in der DB nachschlagen (prüft ob er noch existiert)
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user
