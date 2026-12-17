
import weaviate

from weaviate.classes.init import Auth
from weaviate.classes.config import Configure, Property, DataType

from app.core.config import settings


COLLECTION_NAME = "PalmMindChunks"


def store_vectors(
    chunks: list[str],
    embeddings: list[list[float]],
    document_id: int
) -> list[str]:

    # Connect to Weaviate Cloud
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=settings.WEAVIATE_URL,
        auth_credentials=Auth.api_key(settings.WEAVIATE_API_KEY)
    )

    try:
        # Create the collection if it does not exist
        if not client.collections.exists(COLLECTION_NAME):
            client.collections.create(
                name=COLLECTION_NAME,
                vector_config=Configure.Vectors.self_provided(),
                properties=[
                    Property(
                        name="document_id",
                        data_type=DataType.INT
                    ),
                    Property(
                        name="chunk_text",
                        data_type=DataType.TEXT
                    ),
                    Property(
                        name="chunk_index",
                        data_type=DataType.INT
                    )
                ]
            )

        collection = client.collections.get(COLLECTION_NAME)

        vector_ids = []

        # Store each chunk with its embedding
        for index, chunk in enumerate(chunks):
            result = collection.data.insert(
                properties={
                    "document_id": document_id,
                    "chunk_text": chunk,
                    "chunk_index": index
                },
                vector=embeddings[index]
            )

            vector_ids.append(str(result))

        return vector_ids

    finally:
        client.close()


def search_vectors(
    query_embedding: list[float],
    limit: int = 3
) -> list[dict]:

    # Connect to Weaviate Cloud
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=settings.WEAVIATE_URL,
        auth_credentials=Auth.api_key(settings.WEAVIATE_API_KEY)
    )

    try:
        collection = client.collections.get(COLLECTION_NAME)

        # Search for similar vectors
        results = collection.query.near_vector(
            near_vector=query_embedding,
            limit=limit
        )

        matching_chunks = []

        for result in results.objects:
            matching_chunks.append({
                "document_id": result.properties["document_id"],
                "chunk_text": result.properties["chunk_text"]
            })

        return matching_chunks

    finally:
        client.close()
