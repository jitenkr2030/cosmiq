from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import uvicorn
from loguru import logger

from app.core.config import settings
from app.core.security import verify_token
from app.api.v1.routes_users import router as users_router
from app.api.v1.routes_charts import router as charts_router
from app.api.v1.routes_predictions import router as predictions_router
from app.api.v1.routes_chat import router as chat_router
from app.api.v1.routes_journal import router as journal_router
from app.db.session import engine
from app.models.base import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up Cosmiq backend...")
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    yield
    # Shutdown
    logger.info("Shutting down Cosmiq backend...")


app = FastAPI(
    title="Cosmiq API",
    description="Astrological Intelligence Platform API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(users_router, prefix="/api/v1/users", tags=["users"])
app.include_router(charts_router, prefix="/api/v1/charts", tags=["charts"])
app.include_router(predictions_router, prefix="/api/v1/predictions", tags=["predictions"])
app.include_router(chat_router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(journal_router, prefix="/api/v1/journal", tags=["journal"])


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Cosmiq API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )