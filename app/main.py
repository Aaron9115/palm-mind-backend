
from fastapi import FastAPI

from app.api.documents import router as document_router
from app.api.chat import router as chat_router

from app.core.config import settings

from app.database.connection import engine, Base
from app.database import models


app = FastAPI(
    title=settings.APP_NAME,
    description="Document ingestion and conversational RAG backend",
    version="1.0.0"
)


# Register API routes
app.include_router(document_router)
app.include_router(chat_router)


# Create database tables when the application starts
@app.on_event("startup")
def create_database_tables():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def home() -> dict:
    return {
        "message": "Welcome to RAG Backend",
        "status": "running"
    }


@app.get("/health")
def health_check() -> dict:
    return {
        "status": "healthy",
        "application": settings.APP_NAME
    }
