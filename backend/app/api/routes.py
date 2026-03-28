# routes.py — Haupt-Router: fasst alle Endpunkt-Router zusammen
# Jeder Router ist in einer eigenen Datei definiert (Trennung der Zuständigkeiten).

from fastapi import APIRouter
from app.api.endpoints import health, auth, decks, cards

api_router = APIRouter()

# Health-Check-Endpunkt (GET /health) — für Monitoring und Load Balancer
api_router.include_router(health.router)

# Authentifizierungs-Endpunkte (POST /auth/register, POST /auth/login, GET /auth/me)
api_router.include_router(auth.router)

# Deck-Endpunkte (CRUD für Lernkarten-Stapel)
api_router.include_router(decks.router)

# Karten-Endpunkte (CRUD für Lernkarten + Study-Mode)
api_router.include_router(cards.router)
