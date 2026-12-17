
from app.services.embedding_service import embedding_service
from app.services.vector_service import search_vectors
from app.services.llm_service import generate_answer


def get_rag_response(question: str) -> str:

    # Convert the user's question into an embedding
    question_embedding = embedding_service.generate_embeddings(
        [question]
    )[0]

    # Search Weaviate for relevant document chunks
    matching_chunks = search_vectors(
        query_embedding=question_embedding,
        limit=3
    )

    # Check whether relevant information was found
    if not matching_chunks:
        return "I could not find relevant information in the uploaded documents."

    # Combine the retrieved chunks into one context
    context = "\n\n".join(
        chunk["chunk_text"]
        for chunk in matching_chunks
    )

    # Generate an answer using Gemini
    answer = generate_answer(
        question=question,
        context=context
    )

    return answer
