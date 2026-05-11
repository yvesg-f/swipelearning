# auth.py — Authentifizierungs-Endpunkte
#
# POST /auth/register — Neuen Benutzer anlegen
# POST /auth/login    — Access-Token + Refresh-Token ausstellen
# POST /auth/refresh  — Access-Token erneuern (Token-Rotation)
# POST /auth/logout   — Refresh-Token serverseitig sperren
# GET  /auth/me       — Eigenes Profil abrufen (Token prüfen)

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserOut, Token, TokenRefresh
from app.services.auth_service import (
    get_password_hash,
    authenticate_user,
    create_access_token,
    create_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token,
    get_user_by_username,
    get_user_by_email,
)
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_username(db, user_data.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    if get_user_by_email(db, user_data.email):
        raise HTTPException(status_code=400, detail="Email already registered")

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
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(db, user.id)
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}


@router.post("/refresh", response_model=Token)
def refresh(body: TokenRefresh, db: Session = Depends(get_db)):
    # Rotiert den Refresh-Token: alter Token wird ungültig, neues Paar wird ausgestellt.
    result = rotate_refresh_token(db, body.refresh_token)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    new_refresh, user_id = result
    new_access = create_access_token(data={"sub": str(user_id)})
    return {"access_token": new_access, "token_type": "bearer", "refresh_token": new_refresh}


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(body: TokenRefresh, db: Session = Depends(get_db)):
    # Refresh-Token serverseitig sperren — Access-Token läuft regulär ab (15 Min)
    revoke_refresh_token(db, body.refresh_token)


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
