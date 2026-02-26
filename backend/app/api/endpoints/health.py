import os
import socket
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "instance": socket.gethostname(),
        "pid": os.getpid(),
    }
