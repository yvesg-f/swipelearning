# SwipeLearning

A flashcard-based learning application built as a **Distributed Systems** challenge project.
Users can create decks of flashcards and swipe through them (like/dislike) to mark their
learning progress. The system deliberately runs two stateless backend instances behind a
load balancer to demonstrate horizontal scaling, shared-state management via a central
database, and JWT-based authentication across replicated services.

---

## Project Idea

Traditional flashcard apps run as monoliths. SwipeLearning splits the same functionality
across a load-balanced, multi-instance backend to explore the following distributed systems
concepts first-hand:

- **Stateless service replicas** – any request can be handled by any backend instance
- **Shared persistent state** – a single PostgreSQL database owned by no individual service
- **Distributed authentication** – JWT tokens verified independently by each replica
- **Horizontal scalability** – adding a third backend instance requires zero code changes
- **Observability under load** – k6 load tests expose bottlenecks across the cluster

---

## Planned Architecture

```
Browser
   |
   | HTTP :80
   v
+---------------------------+
|        Nginx              |  <-- reverse proxy + static file server
|  (Load Balancer + SPA)    |
+---------------------------+
   |  round-robin /api/*
   +-------------------+
   |                   |
   v                   v
+----------+     +----------+
| backend1 |     | backend2 |  <-- stateless FastAPI replicas
|  :8000   |     |  :8000   |
+----------+     +----------+
        \             /
         \           /
          v         v
     +------------------+
     |   PostgreSQL 16   |  <-- single source of truth
     |   swipelearning   |
     +------------------+
```

### Component Details

| Layer | Component | Responsibility |
|---|---|---|
| **Client** | Vanilla JS SPA | Renders card decks, swipe UI, login/register forms |
| **Reverse Proxy** | Nginx | Serves `index.html`, proxies `/api/*` to backend pool, round-robin LB |
| **Backend** | FastAPI × 2 | REST API, business logic, JWT validation, SQLAlchemy ORM |
| **Auth** | JWT (python-jose) | Stateless token issued on login, verified on every protected route |
| **Database** | PostgreSQL 16 | Users, decks, cards, swipe history – shared across both replicas |

### Request Flow

```
1. User opens browser  →  Nginx serves index.html + static assets
2. User registers/logs in  →  POST /api/auth/...  →  backend (any replica)
                              backend issues JWT  →  returned to browser
3. User loads decks  →  GET /api/decks  (JWT in Authorization header)
                     →  Nginx routes to backend1 or backend2 (round-robin)
                     →  replica validates JWT locally (no shared session store needed)
                     →  SQLAlchemy queries shared PostgreSQL
                     →  JSON response back through Nginx
4. User swipes card  →  POST /api/cards/{id}/swipe  →  same flow as step 3
```

---

## Tech Stack

| Area | Technology | Why |
|---|---|---|
| **Backend** | Python 3.12 + FastAPI | Async-ready, auto-generated OpenAPI docs, strong type hints via Pydantic |
| **ASGI Server** | Uvicorn | Production-grade ASGI, used directly inside Docker containers |
| **ORM** | SQLAlchemy 2.0 | Declarative models, migration-friendly, works well with async |
| **Authentication** | JWT via python-jose + passlib/bcrypt | Stateless – no sticky sessions, perfect for replicated services |
| **Database** | PostgreSQL 16 | ACID-compliant, excellent concurrency, reliable under load |
| **Frontend** | Vanilla HTML + CSS + JavaScript | No build step, trivially served as static files by Nginx |
| **Reverse Proxy / LB** | Nginx | Round-robin upstream pool, `/api/` path-based routing |
| **Containerisation** | Docker + Docker Compose | One-command local cluster with all services networked together |
| **Load Testing** | k6 | Script-based HTTP load tests, measures replica fairness & throughput |

---

## Project Structure

```
swipelearning/
├── backend/
│   ├── app/
│   │   ├── api/          # Route handlers (auth, decks, cards, swipe)
│   │   ├── core/         # Config, JWT helpers, security utilities
│   │   ├── db/           # Database session factory
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── schemas/      # Pydantic request / response schemas
│   │   ├── services/     # Business logic layer
│   │   └── main.py       # FastAPI app factory
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/
│       ├── api.js        # Fetch wrappers + JWT token management
│       └── app.js        # UI logic, swipe interactions
├── docker/
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── nginx.conf        # Upstream pool + location rules
├── k6/                   # Load test scripts
├── docs/                 # Additional documentation / diagrams
└── docker-compose.yml    # Full cluster definition
```

---

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Compose)

### Run the cluster

```bash
# Build images and start all services
docker compose up --build

# The app is available at http://localhost
```

Services started by Docker Compose:

| Container | Role | Internal address |
|---|---|---|
| `swipelearning-db` | PostgreSQL 16 | `db:5432` |
| `swipelearning-backend1` | FastAPI replica 1 | `backend1:8000` |
| `swipelearning-backend2` | FastAPI replica 2 | `backend2:8000` |
| `swipelearning-nginx` | Load balancer + frontend | `localhost:80` |

### Run load tests

```bash
# Requires k6 installed locally: https://grafana.com/docs/k6/latest/set-up/install-k6/
k6 run k6/<script>.js
```

---

## Key Distributed Systems Properties

### Statelessness
Both backend replicas share no in-memory state. Every request carries a self-contained JWT,
so any replica can authenticate and serve it without coordination.

### Shared Database as Single Source of Truth
All writes (register, create deck, swipe) go to the same PostgreSQL instance.
PostgreSQL's MVCC concurrency control handles concurrent requests from both replicas safely.

### Load Balancing
Nginx distributes requests using round-robin across `backend1` and `backend2`.
Adding `backend3` requires only a new Compose service and a single line in `nginx.conf`.

### Failure Isolation
If one backend replica crashes, Nginx continues routing to the remaining healthy replica.
The database tier is the current single point of failure (acceptable for this challenge scope).

---

## Author

Yves Fricker — OST Distributed Systems, 2026
