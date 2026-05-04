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
- **Observability under load** – k6 and Apache Bench load tests expose bottlenecks across the cluster

---

## Architecture

```
Browser
   |
   | HTTP :80
   v
+---------------------------+
|        Nginx 1.27         |  <-- reverse proxy + static file server
|  (Load Balancer + SPA)    |
+---------------------------+
   |  round-robin /api/*
   +-------------------+
   |                   |
   v                   v
+----------+     +----------+
| backend1 |     | backend2 |  <-- stateless FastAPI replicas (Python 3.13)
|  :8000   |     |  :8000   |
+----------+     +----------+
        \             /
         \           /
          v         v
     +------------------+
     |   PostgreSQL 18   |  <-- single source of truth
     |   swipelearning   |
     +------------------+
```

### Component Details

| Layer | Component | Responsibility |
|---|---|---|
| **Client** | Vanilla JS SPA | Renders card decks, swipe UI, login/register forms |
| **Reverse Proxy** | Nginx 1.27 | Serves `index.html`, proxies `/api/*` to backend pool, round-robin LB |
| **Backend** | FastAPI × 2 | REST API, business logic, JWT validation, SQLAlchemy ORM |
| **Auth** | JWT (python-jose) | Stateless token issued on login, verified on every protected route |
| **Database** | PostgreSQL 18 | Users, decks, cards, swipe history – shared across both replicas |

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
4. User swipes card  →  POST /api/decks/{id}/study  →  same flow as step 3
```

---

## Tech Stack

| Area | Technology | Why |
|---|---|---|
| **Backend** | Python 3.13 + FastAPI | Async-ready, auto-generated OpenAPI docs, strong type hints via Pydantic |
| **ASGI Server** | Uvicorn | Production-grade ASGI, used directly inside Docker containers |
| **ORM** | SQLAlchemy 2.0 | Declarative models, migration-friendly, works well with async |
| **Authentication** | JWT via python-jose + passlib/bcrypt | Stateless – no sticky sessions, perfect for replicated services |
| **Database** | PostgreSQL 18 | ACID-compliant, excellent concurrency, reliable under load |
| **Frontend** | Vanilla HTML + CSS + JavaScript | No build step, trivially served as static files by Nginx |
| **Reverse Proxy / LB** | Nginx 1.27 | Round-robin upstream pool, `/api/` path-based routing |
| **Containerisation** | Docker + Docker Compose | One-command local cluster with all services networked together |
| **Load Testing** | k6 + Apache Bench (ab) | Two independent tools: k6 for scripted scenarios, ab for raw concurrency benchmarks |

---

## Project Structure

```
swipelearning/
├── backend/
│   ├── app/
│   │   ├── api/          # Route handlers (auth, decks, cards, study)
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
│       └── app.js        # UI logic, swipe interactions, card flip animation
├── docker/
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── nginx.conf        # Upstream pool + location rules
├── k6/
│   └── load_test.js      # k6 load test (ramp-up → 20 VUs → ramp-down)
├── loadtest/
│   └── ab_test.sh        # Apache Bench load test via Docker (no install needed)
├── .env.example          # Secret key template (copy to .env before first run)
└── docker-compose.yml    # Full cluster definition
```

---

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Compose)
- [k6](https://grafana.com/docs/k6/latest/set-up/install-k6/) (only for k6 load tests)
- Apache Bench runs via Docker — no extra installation needed

### 1. Configure secrets

```bash
# Copy the example env file and set your own secret key
cp .env.example .env
```

Then open `.env` and replace the placeholder with a real key:

```bash
# Generate a cryptographically strong key (Python required)
python -c "import secrets; print(secrets.token_hex(32))"
```

Paste the output as the value for `SECRET_KEY` in `.env`. This file is gitignored and never committed.

### 2. Run the cluster

```bash
# Build images and start all services
docker compose up --build

# The app is available at http://localhost
```

Services started by Docker Compose:

| Container | Role | Internal address |
|---|---|---|
| `swipelearning-db` | PostgreSQL 18 | `db:5432` |
| `swipelearning-backend1` | FastAPI replica 1 | `backend1:8000` |
| `swipelearning-backend2` | FastAPI replica 2 | `backend2:8000` |
| `swipelearning-nginx` | Load balancer + frontend | `localhost:80` |

Verify all containers are healthy before running tests:

```bash
docker compose ps
```

### 3. Run load tests

**k6** — scripted scenario with ramp-up, JWT auth, custom metrics:

```bash
k6 run k6/load_test.js
```

**Apache Bench** — raw concurrency benchmark, runs via Docker (no install needed):

```bash
# 1000 requests, 100 concurrent — shows round-robin distribution via /api/health
docker run --rm httpd:alpine ab -n 1000 -c 100 http://host.docker.internal/api/health

# Or use the included script (Git Bash / WSL):
bash loadtest/ab_test.sh
```

---

## Load Test Results

### k6 (20 VUs, 50 s)

| Metric | Value |
|---|---|
| Total requests | 1 853 |
| Throughput | 35.8 req/s |
| p(95) latency | 36.6 ms |
| Error rate | 0.00 % |
| All checks | ✓ 100 % |

### Apache Bench (100 concurrent, 1 000 requests)

| Metric | Value |
|---|---|
| Total requests | 1 000 |
| Throughput | 1 225 req/s |
| Mean latency | 77 ms |
| p(95) latency | 113 ms |
| Failed requests | 0 |
| Nginx version | 1.27.5 |

Both tools confirm zero errors under load, with all requests successfully distributed across both backend replicas.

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

## Frontend — Card Flip Animation

The flashcard flip effect is implemented with pure CSS 3D transforms, triggered by a single
JavaScript class toggle:

- **CSS** (`style.css`): `.flashcard` has `perspective: 1200px`; the inner wrapper uses
  `transform-style: preserve-3d` and `transition: transform .55s`. The back face starts at
  `rotateY(180deg)` and both faces have `backface-visibility: hidden`.
- **JS** (`app.js`): `flipCard()` adds the class `flipped` to `#flashcard`, which applies
  `rotateY(180deg)` to the inner wrapper — CSS handles the rest.

---

## Security

JWT authentication follows OWASP best practices:

| Measure | Implementation |
|---|---|
| Password storage | bcrypt hash via passlib — plaintext never persisted |
| Secret management | `SECRET_KEY` loaded exclusively from environment variable, no hardcoded default |
| Token lifetime | 60-minute expiry (OWASP recommendation for access tokens) |
| Transport | Bearer token in `Authorization` header, never in URL |
| Stateless validation | Each replica verifies the JWT signature independently — no shared session store |

---

## Author

Yves Fricker — OST Distributed Systems, 2026
