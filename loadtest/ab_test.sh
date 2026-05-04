#!/usr/bin/env bash
# Apache Bench Load Test — SwipeLearning
#
# Ergänzt k6 mit Apache Bench (ab) — läuft via Docker, keine Installation nötig.
# Fokus: /api/health zeigt Round-Robin zwischen backend1 und backend2.
#
# Voraussetzung: Docker läuft (docker compose up -d)
#
# Run (Git Bash / WSL):
#   bash loadtest/ab_test.sh
#
# Auf Windows kann "host.docker.internal" die Nginx-Instanz erreichen,
# die auf dem Host auf Port 80 läuft.

set -euo pipefail

HOST="${1:-host.docker.internal}"
BASE_URL="http://$HOST"

AB="docker run --rm httpd:alpine ab"

echo "============================================"
echo "  Apache Bench Load Test — SwipeLearning"
echo "  Ziel: $BASE_URL"
echo "============================================"
echo ""

# ── Test 1: Health-Endpoint ───────────────────────────────────────────────────
# Zeigt Round-Robin: beide Backends antworten abwechselnd
echo "--- Test 1: /api/health  (1000 Requests, 100 concurrent) ---"
$AB -n 1000 -c 100 "$BASE_URL/api/health"
echo ""

# ── Test 2: Deck-Liste ────────────────────────────────────────────────────────
# Öffentlich lesbar oder 401 — trotzdem Last auf dem Stack
echo "--- Test 2: /api/decks/  (500 Requests, 50 concurrent) ---"
$AB -n 500 -c 50 "$BASE_URL/api/decks/"
echo ""

echo "============================================"
echo "  Test abgeschlossen."
echo "  Vergleich mit k6: k6 run k6/load_test.js"
echo "============================================"
