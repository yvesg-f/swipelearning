# auth.py — Authentifizierungs-Endpunkte
#
# POST /auth/register — Neuen Benutzer anlegen
# POST /auth/login    — JWT-Token ausstellen
# GET  /auth/me       — Eigenes Profil abrufen (Token prüfen)
#
# Kein Session-Speicher nötig: Der Client bekommt beim Login ein JWT,
# speichert es im LocalStorage und schickt es bei jeder Anfrage mit.

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserOut, Token
from app.services.auth_service import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    get_user_by_username,
    get_user_by_email,
)
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Prüfen ob Username oder E-Mail bereits vergeben sind
    if get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    if get_user_by_email(db, user_data.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    # Passwort mit bcrypt hashen (nie im Klartext speichern)
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # OAuth2PasswordRequestForm erwartet application/x-www-form-urlencoded
    # mit den Feldern "username" und "password"
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # JWT erstellen und zurückgeben. Der Client speichert dieses Token
    # und schickt es bei jeder weiteren Anfrage mit.
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    # Gibt das eigene Profil zurück — JWT wird in get_current_user geprüft
    return current_user
