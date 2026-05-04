# cards.py — CRUD-Endpunkte für Lernkarten + Study-Modus
#
# Alle Endpunkte sind durch JWT geschützt.
# Ein Benutzer kann nur Karten in seinen eigenen Decks verwalten.

from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.models.deck import Deck
from app.models.card import Card, StudyProgress
from app.schemas.card import CardCreate, CardUpdate, CardOut, StudyAnswer, StudyProgressOut
from app.api.deps import get_current_user

router = APIRouter(tags=["cards"])


# ── Karten CRUD ───────────────────────────────────────────────────────────────

@router.get("/decks/{deck_id}/cards", response_model=List[CardOut])
def get_cards(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Prüfen ob das Deck dem User gehört, dann alle Karten zurückgeben
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == current_user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    return deck.cards


@router.post("/decks/{deck_id}/cards", response_model=CardOut, status_code=status.HTTP_201_CREATED)
def create_card(
    deck_id: int,
    card_data: CardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Neue Karte (Vorder- und Rückseite) in einem Deck anlegen
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == current_user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    card = Card(**card_data.model_dump(), deck_id=deck_id)
    db.add(card)
    db.commit()
    db.refresh(card)
    return card


@router.put("/cards/{card_id}", response_model=CardOut)
def update_card(
    card_id: int,
    card_data: CardUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Karte aktualisieren — JOIN auf Deck stellt sicher, dass der User Eigentümer ist
    card = (
        db.query(Card)
        .join(Deck)
        .filter(Card.id == card_id, Deck.user_id == current_user.id)
        .first()
    )
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    for field, value in card_data.model_dump(exclude_unset=True).items():
        setattr(card, field, value)
    db.commit()
    db.refresh(card)
    return card


@router.delete("/cards/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(
    card_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Karte löschen (inkl. zugehöriger StudyProgress-Einträge via cascade)
    card = (
        db.query(Card)
        .join(Deck)
        .filter(Card.id == card_id, Deck.user_id == current_user.id)
        .first()
    )
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    db.delete(card)
    db.commit()


# ── Study-Modus ───────────────────────────────────────────────────────────────

@router.get("/decks/{deck_id}/study", response_model=List[CardOut])
def get_study_cards(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Alle Karten eines Decks zum Lernen laden (Reihenfolge von der DB)
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == current_user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    return deck.cards


@router.post("/decks/{deck_id}/study")
def submit_study_answer(
    deck_id: int,
    answer: StudyAnswer,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Lernfortschritt speichern: known=True (gewusst) oder known=False (nicht gewusst).
    # StudyProgress wird angelegt oder aktualisiert (Upsert-Muster).
    card = (
        db.query(Card)
        .join(Deck)
        .filter(Card.id == answer.card_id, Deck.id == deck_id, Deck.user_id == current_user.id)
        .first()
    )
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    # Bestehenden Fortschritt suchen
    progress = (
        db.query(StudyProgress)
        .filter(
            StudyProgress.user_id == current_user.id,
            StudyProgress.card_id == answer.card_id,
        )
        .first()
    )
    if progress:
        # Bestehenden Eintrag aktualisieren
        progress.known = answer.known
        progress.last_reviewed = datetime.now(timezone.utc)
    else:
        # Neuen Eintrag anlegen (erster Durchgang)
        progress = StudyProgress(
            user_id=current_user.id,
            card_id=answer.card_id,
            known=answer.known,
        )
        db.add(progress)
    db.commit()
    return {"message": "Progress saved"}


@router.get("/decks/{deck_id}/progress", response_model=List[StudyProgressOut])
def get_study_progress(
    deck_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Lernfortschritt für alle Karten eines Decks abrufen
    deck = db.query(Deck).filter(Deck.id == deck_id, Deck.user_id == current_user.id).first()
    if not deck:
        raise HTTPException(status_code=404, detail="Deck not found")
    return (
        db.query(StudyProgress)
        .join(Card)
        .filter(Card.deck_id == deck_id, StudyProgress.user_id == current_user.id)
        .all()
    )
