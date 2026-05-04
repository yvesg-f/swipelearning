# models/card.py — SQLAlchemy-Modelle für Lernkarten und Lernfortschritt
# Definiert die Tabellen "cards" und "study_progress" in PostgreSQL.

from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.database import Base


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    front = Column(Text, nullable=False)  # Vorderseite der Lernkarte (Frage)
    back = Column(Text, nullable=False)   # Rückseite der Lernkarte (Antwort)
    deck_id = Column(Integer, ForeignKey("decks.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    deck = relationship("Deck", back_populates="cards")
    # Lernfortschritt-Einträge werden beim Löschen der Karte auch gelöscht
    study_progress = relationship("StudyProgress", back_populates="card", cascade="all, delete-orphan")


class StudyProgress(Base):
    __tablename__ = "study_progress"
    # Jeder User kann pro Karte nur einen Fortschritts-Eintrag haben
    __table_args__ = (UniqueConstraint("user_id", "card_id", name="uq_user_card"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    known = Column(Boolean, default=False)         # True = gewusst, False = nicht gewusst
    last_reviewed = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="study_progress")
    card = relationship("Card", back_populates="study_progress")
