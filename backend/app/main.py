# main.py — Einstiegspunkt der FastAPI-Applikation
# FastAPI ist ein modernes Python-Web-Framework (ASGI), das HTTP-Anfragen
# asynchron verarbeitet. Uvicorn ist der ASGI-Server, der FastAPI ausführt.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import api_router
from app.db.init_db import init_db

# FastAPI-Instanz erstellen
app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION)

# ── CORS-Middleware ───────────────────────────────────────────────────────────
# CORS erlaubt dem Browser, Anfragen an eine andere Origin zu senden.
# Da Nginx als Reverse Proxy davor liegt, sieht der Browser nur eine einzige
# Origin → CORS wäre nicht nötig, aber schadet auch nicht als Fallback.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Im Produktionsbetrieb auf die eigene Domain einschränken
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    # Beim Start Tabellen anlegen, falls sie noch nicht existieren.
    # Ein Advisory Lock verhindert Race Conditions, wenn beide Instanzen
    # gleichzeitig starten und gleichzeitig CREATE TABLE ausführen wollen.
    init_db()


# Alle Routen (health, auth, decks, cards) einbinden
app.include_router(api_router)
