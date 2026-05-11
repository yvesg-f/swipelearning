# models/user.py — SQLAlchemy-Modell für Benutzer
# Definiert die "users"-Tabelle in PostgreSQL.

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    # Passwort wird NIE im Klartext gespeichert, nur als bcrypt-Hash
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Beziehungen: Löschen eines Users löscht auch alle seine Decks und Fortschritte
    decks = relationship("Deck", back_populates="owner", cascade="all, delete-orphan")
    study_progress = relationship("StudyProgress", back_populates="user", cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
