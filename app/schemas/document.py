
from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    message: str
    document_id: int
    filename: str
    chunking_strategy: str
    total_chunks: int
