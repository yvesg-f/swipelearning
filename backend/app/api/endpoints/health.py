# health.py — Health-Check-Endpunkt
#
# Monitoring-Tools oder der Load Balancer können diesen Endpunkt abfragen,
# um zu prüfen, ob die Instanz läuft.
# Die Antwort enthält den Hostname (= Container-ID) und die Prozess-ID,
# damit man sehen kann, welche Instanz (backend1 oder backend2) antwortet.

import os
import socket
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    # Gibt den Status der Instanz zurück.
    # "instance" zeigt den Hostnamen des Containers — so sieht man beim Testen,
    # dass Nginx tatsächlich zwischen den zwei Backend-Instanzen wechselt.
    return {
        "status": "ok",
        "instance": socket.gethostname(),  # z.B. "swipelearning-backend1"
        "pid": os.getpid(),                # Prozess-ID der laufenden Instanz
    }
