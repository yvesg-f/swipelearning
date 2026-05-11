# init_db.py — Datenbanktabellen beim Start anlegen
# Wird einmalig beim Applikationsstart aufgerufen.

from sqlalchemy import text
from app.db.database import engine, Base

# Alle Modelle importieren, damit SQLAlchemy sie kennt, bevor create_all läuft
from app.models.user import User                 # noqa: F401
from app.models.deck import Deck                 # noqa: F401
from app.models.card import Card, StudyProgress  # noqa: F401
from app.models.refresh_token import RefreshToken  # noqa: F401


def init_db():
    with engine.begin() as conn:
        # Advisory Lock: PostgreSQL-Lock auf Applikationsebene (kein Table-Lock).
        # Verhindert Race Condition, wenn backend1 und backend2 gleichzeitig
        # starten und beide versuchen, CREATE TABLE auszuführen.
        # Der zweite startet erst, wenn der erste fertig ist.
        conn.execute(text("SELECT pg_advisory_xact_lock(1234567890)"))
        # Erstellt alle Tabellen, die noch nicht existieren (idempotent).
        Base.metadata.create_all(bind=conn)
