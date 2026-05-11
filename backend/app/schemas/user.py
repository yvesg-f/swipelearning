# schemas/user.py — Pydantic-Schemas für Benutzer-Daten
# Pydantic validiert automatisch alle Ein- und Ausgaben der API.
# "In" = Daten vom Client; "Out" = Daten an den Client.

from pydantic import BaseModel, EmailStr
from datetime import datetime


class UserCreate(BaseModel):
    # Eingabe-Schema für die Registrierung
    username: str
    email: EmailStr  # Pydantic prüft, ob die E-Mail-Adresse gültig ist
    password: str    # Klartext — wird im Endpoint sofort gehasht


class UserOut(BaseModel):
    # Ausgabe-Schema — Passwort wird NIE zurückgegeben
    model_config = {"from_attributes": True}  # Erlaubt Konvertierung von SQLAlchemy-Objekten

    id: int
    username: str
    email: str
    created_at: datetime


class Token(BaseModel):
    # Ausgabe-Schema für Login und Refresh — enthält Access- und Refresh-Token
    access_token: str
    token_type: str = "bearer"
    refresh_token: str


class TokenRefresh(BaseModel):
    # Eingabe-Schema für POST /auth/refresh und POST /auth/logout
    refresh_token: str
