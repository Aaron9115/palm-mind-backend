
from sentence_transformers import SentenceTransformer


class EmbeddingService:

    def __init__(self):
        # Load the embedding model
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def generate_embeddings(
        self,
        texts: list[str]
    ) -> list[list[float]]:

        if not texts:
            return []

        # Convert text into numerical vectors
        embeddings = self.model.encode(texts)

        return embeddings.tolist()


# Create one embedding service for the application
embedding_service = EmbeddingService()
