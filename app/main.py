
from fastapi import FastAPI
from sqlalchemy import inspect, text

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


app.include_router(document_router)
app.include_router(chat_router)


@app.on_event("startup")
def create_database_tables():

    Base.metadata.create_all(bind=engine)

    # Add session_id to existing booking tables if needed
    inspector = inspect(engine)
    booking_columns = [
        column["name"]
        for column in inspector.get_columns("bookings")
    ]

    if "session_id" not in booking_columns:

        with engine.begin() as connection:

            connection.execute(
                text(
                    "ALTER TABLE bookings "
                    "ADD COLUMN session_id VARCHAR(255)"
                )
            )

            # Keep existing bookings under unique legacy IDs
            connection.execute(
                text(
                    "UPDATE bookings "
                    "SET session_id = 'legacy-' || id "
                    "WHERE session_id IS NULL"
                )
            )

    # Prevent duplicate session IDs
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE UNIQUE INDEX IF NOT EXISTS "
                "ix_bookings_session_id "
                "ON bookings (session_id)"
            )
        )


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
