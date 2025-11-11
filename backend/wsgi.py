#!/usr/bin/env python3
"""
WSGI entry point for Cosmiq backend
"""

import os
from app.main import app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "wsgi:app",
        host="0.0.0.0",
        port=8000,
        workers=4,
        log_level="info"
    )