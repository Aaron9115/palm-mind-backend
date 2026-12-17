
import weaviate

from weaviate.classes.init import (
    Auth,
    AdditionalConfig,
    Timeout
)
from weaviate.classes.config import Configure, Property, DataType

from app.core.config import settings


COLLECTION_NAME = "PalmMindChunks"


def connect_to_weaviate():

    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=settings.WEAVIATE_URL,
        auth_credentials=Auth.api_key(settings.WEAVIATE_API_KEY),
        additional_config=AdditionalConfig(
            timeout=Timeout(
                init=30,
                query=60,
                insert=120
            )
        )
    )

    return client


def store_vectors(
    chunks: list[str],
    embeddings: list[list[float]],
    document_id: int
) -> list[str]:

    client = connect_to_weaviate()

    try:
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

    client = connect_to_weaviate()

    try:
        collection = client.collections.get(COLLECTION_NAME)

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
