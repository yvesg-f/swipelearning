# database.py — SQLAlchemy-Setup für die PostgreSQL-Verbindung
# SQLAlchemy 2.0 wird als ORM (Object-Relational Mapper) verwendet.
# Jede HTTP-Anfrage bekommt eine eigene DB-Session (get_db), die nach
# Abschluss der Anfrage automatisch geschlossen wird.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

# Engine = Verbindungspool zur PostgreSQL-Datenbank
engine = create_engine(settings.DATABASE_URL)

# SessionLocal = Factory für DB-Sessions (eine Session pro Request)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    # Basisklasse für alle ORM-Modelle (User, Deck, Card, ...)
    pass


def get_db():
    # Dependency Injection für FastAPI-Endpoints.
    # yield gibt die Session zurück; finally stellt sicher, dass sie
    # immer geschlossen wird (auch bei Exceptions).
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
