
import re


def fixed_size_chunking(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50
) -> list[str]:
    """
    Split text into fixed-size chunks with some overlap.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def sentence_chunking(
    text: str,
    max_chunk_size: int = 500
) -> list[str]:
    """
    Split text into chunks based on sentences.
    """

    if max_chunk_size <= 0:
        raise ValueError("Maximum chunk size must be greater than zero.")

    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    chunks = []
    current_chunk = ""

    for sentence in sentences:

        if not sentence:
            continue

        if len(sentence) > max_chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            chunks.extend(
                fixed_size_chunking(sentence, max_chunk_size, 0)
            )
            continue

        if not current_chunk:
            current_chunk = sentence

        elif len(current_chunk) + len(sentence) + 1 <= max_chunk_size:
            current_chunk += " " + sentence

        else:
            chunks.append(current_chunk)
            current_chunk = sentence

    if current_chunk:
        chunks.append(current_chunk)

    return chunks
