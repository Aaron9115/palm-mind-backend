
from app.services.extraction_service import extract_text
from app.services.chunking_service import (
    fixed_size_chunking,
    sentence_chunking
)


def process_document(
    file_path: str,
    chunking_strategy: str
) -> list[str]:

    # Extract text from the uploaded document
    text = extract_text(file_path)

    # Split the text using the selected strategy
    if chunking_strategy == "fixed":
        chunks = fixed_size_chunking(text)

    elif chunking_strategy == "sentence":
        chunks = sentence_chunking(text)

    else:
        raise ValueError(
            "Invalid chunking strategy. Choose 'fixed' or 'sentence'."
        )

    return chunks
