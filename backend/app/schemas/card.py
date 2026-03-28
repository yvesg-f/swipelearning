# schemas/card.py — Pydantic-Schemas für Karten- und Lernfortschritts-Daten

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CardCreate(BaseModel):
    # Eingabe-Schema: Vorder- und Rückseite (beide Pflichtfelder)
    front: str
    back: str


class CardUpdate(BaseModel):
    # Alle Felder optional → nur geänderte Felder werden überschrieben
    front: Optional[str] = None
    back: Optional[str] = None


class CardOut(BaseModel):
    # Ausgabe-Schema für eine einzelne Karte
    model_config = {"from_attributes": True}

    id: int
    front: str
    back: str
    deck_id: int
    created_at: datetime


class StudyAnswer(BaseModel):
    # Eingabe-Schema wenn der User eine Karte bewertet
    card_id: int
    known: bool  # True = Karte gewusst, False = nicht gewusst


class StudyProgressOut(BaseModel):
    # Ausgabe-Schema für den Lernfortschritt einer Karte
    model_config = {"from_attributes": True}

    card_id: int
    known: bool
    last_reviewed: datetime
