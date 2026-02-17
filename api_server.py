"""
FastAPI Server Entry Point
Run with: python api_server.py
Or: uvicorn api_server:app --reload
"""
import uvicorn
from app.api.main import app

if __name__ == "__main__":
    uvicorn.run(
        "app.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
