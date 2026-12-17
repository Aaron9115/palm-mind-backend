
import os
import shutil
import tempfile

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Document, DocumentChunk
from app.services.document_service import process_document
from app.services.embedding_service import embedding_service
from app.services.vector_service import store_vectors
from app.schemas.document import DocumentUploadResponse


router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    chunking_strategy: str = Form("fixed"),
    db: Session = Depends(get_db)
):
    if not file.filename or not file.filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    file_extension = os.path.splitext(file.filename)[1]

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=file_extension
    ) as temp_file:
        shutil.copyfileobj(file.file, temp_file)
        temp_file_path = temp_file.name

    try:
        # Extract text and split it into chunks
        chunks = process_document(
            temp_file_path,
            chunking_strategy
        )

        # Create a document record in SQLite
        document = Document(
            filename=file.filename,
            file_type=file_extension.lower(),
            chunking_strategy=chunking_strategy,
            total_chunks=len(chunks)
        )

        db.add(document)
        db.flush()

        # Generate embeddings for all chunks
        embeddings = embedding_service.generate_embeddings(chunks)

        # Store the chunks and embeddings in Weaviate
        vector_ids = store_vectors(
            chunks,
            embeddings,
            document.id
        )

        # Save chunk information and Weaviate IDs in SQLite
        for index, chunk in enumerate(chunks):
            document_chunk = DocumentChunk(
                document_id=document.id,
                chunk_text=chunk,
                vector_id=vector_ids[index]
            )

            db.add(document_chunk)

        # Save all database changes
        db.commit()
        db.refresh(document)

        return DocumentUploadResponse(
            message="Document uploaded and stored successfully",
            document_id=document.id,
            filename=file.filename,
            chunking_strategy=chunking_strategy,
            total_chunks=len(chunks)
        )

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        db.rollback()
        print("Document processing error:", str(error))
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the document."
        )

    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
