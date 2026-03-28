# config.py — Zentrale Konfiguration der Applikation
# Pydantic liest Werte automatisch aus Umgebungsvariablen oder einer .env-Datei.
# Dadurch sind Secrets (DB-Passwort, JWT-Key) nicht im Code hart kodiert.

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "SwipeLearning API"
    VERSION: str = "1.0.0"

    # PostgreSQL-Verbindungs-URL — wird via docker-compose als Env-Variable gesetzt
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/swipelearning"

    # JWT-Konfiguration:
    # Beide Backend-Instanzen kennen denselben SECRET_KEY → JWT ist
    # instanzübergreifend gültig, kein Sticky-Session nötig.
    SECRET_KEY: str = "changeme-super-secret-key-for-jwt-swipelearning-2026"
    ALGORITHM: str = "HS256"                  # HMAC-SHA-256
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # Token läuft nach 24h ab

    class Config:
        env_file = ".env"


# Einzige Settings-Instanz, die überall importiert wird
settings = Settings()
