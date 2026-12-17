
from app.services.embedding_service import EmbeddingService


def test_generate_embeddings():

    service = EmbeddingService()

    texts = [
        "Palm Mind assignment Task.",
        "RAG uses document retrieval to answer questions."
    ]

    embeddings = service.generate_embeddings(texts)

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 384
    assert len(embeddings[1]) == 384
