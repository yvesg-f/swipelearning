# decks.py — CRUD-Endpunkte für Lernkarten-Stapel (Decks)
#
# Alle Endpunkte sind durch JWT geschützt (Depends(get_current_user)).
# Ein Benutzer sieht und verwaltet nur seine eigenen Decks (user_id-Filter).

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.user import User
from app.models.deck import Deck
from app.models.card import Card
from app.schemas.deck import DeckCreate, DeckUpdate, DeckOut
from app.api.deps import get_current_user

router = APIRouter(prefix="/decks", tags=["decks"])


@router.get("/", response_model=List[DeckOut])
def get_decks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Alle Decks des eingeloggten Benutzers laden, inkl. Anzahl Karten pro Deck
    rows = (
        db.query(Deck, func.count(Card.id).label("card_count"))
        .outerjoin(Card, Card.deck_id == Deck.id)
        .filter(Deck.user_id == current_user.id)
        .group_by(Deck.id)
        .all()
    )
    # Ergebnis in DeckOut-Objekte umwandeln
    result = []
    for deck, card_count in rows:
        result.append(
            DeckOut(
                id=deck.id,
                title=deck.title,
                description=deck.description,
                user_id=deck.user_id,
                created_at=deck.created_at,
                updated_at=deck.updated_at,
                card_count=card_count,
            )
        )
    return result


@router.post("/", response_model=DeckOut, status_code=status.HTTP_201_CREATED)
def create_deck(
    deck_data: DeckCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Neues Deck anlegen — user_id wird aus dem JWT-Token gesetzt, nicht vom Client
    deck = Deck(**deck_data.model_dump(), user_id=current_user.id)
    db.add(deck)
    db.commit()
    db.refresh(deck)
    return DeckOut(
        id=deck.id,
        title=deck.title,
        description=deck.description,
        user_id=deck.user_id,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
        card_count=0,  # Neues Deck hat noch keine Karten
    )


@router.get("/{deck_id}", response_model=DeckOut)
def get_deck(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Ein einzelnes Deck laden — nur wenn es dem eingeloggten User gehört
    row = (
        db.query(Deck, func.count(Card.id).label("card_count"))
        .outerjoin(Card, Card.deck_id == Deck.id)
        .filter(Deck.id == deck_id, Deck.user_id == current_user.id)
        .group_by(Deck.id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Deck not found")
    deck, card_count = row
    return DeckOut(
        id=deck.id,
        title=deck.title,
        description=deck.description,
        user_id=deck.user_id,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
        card_count=card_count,
    )


@router.put("/{deck_id}", response_model=DeckOut)
def update_deck(
    deck_id: int,
    deck_data: DeckUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Deck aktualisieren (nur Felder, die im Request angegeben sind)
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == current_user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    for field, value in deck_data.model_dump(exclude_unset=True).items():
        setattr(deck, field, value)
    db.commit()
    db.refresh(deck)
    card_count = db.query(func.count(Card.id)).filter(Card.deck_id == deck_id).scalar()
    return DeckOut(
        id=deck.id,
        title=deck.title,
        description=deck.description,
        user_id=deck.user_id,
        created_at=deck.created_at,
        updated_at=deck.updated_at,
        card_count=card_count,
    )


@router.delete("/{deck_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_deck(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Deck löschen — cascade löscht auch alle zugehörigen Karten (Deck-Modell)
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == current_user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    db.delete(deck)
    db.commit()
