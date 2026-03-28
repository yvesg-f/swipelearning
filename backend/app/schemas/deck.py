# schemas/deck.py — Pydantic-Schemas für Deck-Daten

from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DeckCreate(BaseModel):
    # Eingabe-Schema: nur Titel (Pflicht) und Beschreibung (optional)
    title: str
    description: Optional[str] = None


class DeckUpdate(BaseModel):
    # Alle Felder optional → nur geänderte Felder werden überschrieben
    title: Optional[str] = None
    description: Optional[str] = None


class DeckOut(BaseModel):
    # Ausgabe-Schema — inkl. berechneter Kartenanzahl
    model_config = {"from_attributes": True}

    id: int
    title: str
    description: Optional[str]
    user_id: int
    created_at: datetime
    updated_at: datetime
    card_count: int = 0  # Anzahl Karten im Deck (via SQL COUNT berechnet)
