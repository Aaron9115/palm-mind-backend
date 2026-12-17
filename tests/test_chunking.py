
from app.services.chunking_service import (
    fixed_size_chunking,
    sentence_chunking
)


def test_fixed_size_chunking():

    text = "A" * 1200

    chunks = fixed_size_chunking(
        text,
        chunk_size=500,
        overlap=50
    )

    assert len(chunks) == 3
    assert len(chunks[0]) == 500
    assert len(chunks[1]) == 500


def test_sentence_chunking():

    text = (
        "Palm Mind is a RAG project. "
        "It processes documents. "
        "It uses embeddings for search."
    )

    chunks = sentence_chunking(text, max_chunk_size=50)

    assert len(chunks) > 1

    for chunk in chunks:
        assert len(chunk) <= 50


def test_invalid_chunk_size():

    text = "Palm Mind project"

    try:
        fixed_size_chunking(text, chunk_size=0)
        assert False
    except ValueError:
        assert True
 