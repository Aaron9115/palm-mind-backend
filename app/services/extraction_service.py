
from pathlib import Path
import pymupdf


def extract_text(file_path: str) -> str:
    """
    Extract text from a PDF or TXT file.
    """

    path = Path(file_path)
    file_extension = path.suffix.lower()

    if file_extension == ".txt":
        text = path.read_text(encoding="utf-8")

    elif file_extension == ".pdf":
        text = ""

        with pymupdf.open(file_path) as pdf_document:
            for page in pdf_document:
                text += page.get_text() + "\n"

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    if not text.strip():
        raise ValueError("The uploaded document contains no extractable text.")

    return text
