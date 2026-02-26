# SwipeLearning — Architecture Documentation

## Overview

SwipeLearning is a distributed flashcard learning platform built for the Distributed Systems course (FS 2026). The system demonstrates horizontal scaling, load balancing, stateless services, and failover resilience.

---

## System Architecture

```
Browser
  │
  ▼
┌─────────────────────────────────┐
│  Nginx (port 80)                │
│  • Serves frontend static files │
│  • Load balances API requests   │
│  • Round-robin between backends │
└─────────┬───────────────────────┘
          │  /api/* (round-robin)
     ┌────┴────┐
     ▼         ▼
┌─────────┐ ┌─────────┐
│Backend 1│ │Backend 2│   (FastAPI + Uvicorn)
│ :8000   │ │ :8000   │
└────┬────┘ └────┬────┘
     └─────┬─────┘
           ▼
   ┌───────────────┐
   │  PostgreSQL   │   (persistent Docker volume)
   │     :5432     │
   └───────────────┘
```

---

## Components

### Frontend
- **Technology:** Vanilla HTML / CSS / JavaScript
- **Served by:** Nginx (static files from `/usr/share/nginx/html`)
- **API calls:** All requests go to `/api/*` which Nginx proxies to the backend pool

### Load Balancer (Nginx)
- **Algorithm:** Round-robin (default)
- **Config:** `docker/nginx.conf`
- **Behavior:** If one backend instance goes down, Nginx automatically routes all traffic to the remaining instance
- **Frontend + proxy in one container** to keep the architecture simple

### Backend (×2)
- **Technology:** Python 3.12, FastAPI, Uvicorn
- **Stateless:** No in-memory session state — all state lives in PostgreSQL
- **Authentication:** JWT tokens (verified on every request)
- **Both instances use the same SECRET_KEY** so tokens are valid on either instance
- **Auto-init:** On startup, `init_db()` creates all database tables if they don't exist

### Database
- **Technology:** PostgreSQL 16
- **Persistence:** Docker named volume `postgres_data`
- **Schema:** Managed by SQLAlchemy's `create_all()` — no external migration tool needed for this project

---

## Data Model

```
users
  id, username, email, hashed_password, created_at

decks
  id, title, description, user_id → users.id, created_at, updated_at

cards
  id, front, back, deck_id → decks.id, created_at, updated_at

study_progress
  id, user_id → users.id, card_id → cards.id, known (bool), last_reviewed
  UNIQUE(user_id, card_id)
```

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | — | Register new user |
| POST | `/auth/login` | — | Login, returns JWT |
| GET | `/auth/me` | ✓ | Get current user |
| GET | `/health` | — | Health check (returns hostname) |
| GET | `/decks/` | ✓ | List user's decks |
| POST | `/decks/` | ✓ | Create deck |
| GET | `/decks/{id}` | ✓ | Get deck details |
| PUT | `/decks/{id}` | ✓ | Update deck |
| DELETE | `/decks/{id}` | ✓ | Delete deck + cards |
| GET | `/decks/{id}/cards` | ✓ | List cards in deck |
| POST | `/decks/{id}/cards` | ✓ | Create card |
| PUT | `/cards/{id}` | ✓ | Update card |
| DELETE | `/cards/{id}` | ✓ | Delete card |
| GET | `/decks/{id}/study` | ✓ | Get cards for study session |
| POST | `/decks/{id}/study` | ✓ | Submit known/unknown answer |
| GET | `/decks/{id}/progress` | ✓ | Get study progress for deck |

---

## Security

- Passwords hashed with **bcrypt** (passlib)
- **JWT** signed with HS256 — expiry 24 hours
- All deck/card endpoints verify ownership (`user_id == current_user.id`)
- CORS configured to allow all origins (development mode)

---

## Running the Project

```bash
# Start everything (DB + 2 backend instances + Nginx)
docker compose up --build

# App is available at:
http://localhost

# API docs (Swagger UI) at:
http://localhost/api/docs

# Shut down one backend to test failover:
docker stop swipelearning-backend2
# The app continues to work via backend1

# Restart it:
docker start swipelearning-backend2
```

---

## Load Testing (k6)

See `k6/load_test.js`. Run with:

```bash
k6 run k6/load_test.js
```

The test:
1. Registers a unique user
2. Logs in and retrieves a JWT
3. Hammers the `/api/decks/` endpoint with 20 virtual users for 30 seconds
4. Reports request rate, p95 latency, and error rate

---

## Failover Demonstration

During the final presentation:

1. Show `docker ps` — both backends running
2. Use the app normally (login, create deck, study)
3. Run `docker stop swipelearning-backend2`
4. Reload the app — it continues working (backend1 serves all traffic)
5. Check `/api/health` — hostname changes on each reload in normal mode
6. Run k6 load test during failover to show degraded-but-alive behavior
7. `docker start swipelearning-backend2` — both instances resume
