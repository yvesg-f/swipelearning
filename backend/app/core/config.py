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
    # SECRET_KEY muss zwingend als Umgebungsvariable gesetzt sein (kein Default).
    SECRET_KEY: str
    ALGORITHM: str = "HS256"                  # HMAC-SHA-256
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15     # Kurze Lebensdauer — Refresh-Token übernimmt die Erneuerung
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7        # Refresh-Token: 7 Tage (wird bei jeder Nutzung rotiert)

    class Config:
        env_file = ".env"


# Einzige Settings-Instanz, die überall importiert wird
settings = Settings()
