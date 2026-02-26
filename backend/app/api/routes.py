from fastapi import APIRouter
from app.api.endpoints import health, auth, decks, cards

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(decks.router)
api_router.include_router(cards.router)
