
from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import get_rag_response
from app.services.memory_service import (
    save_message,
    get_chat_history
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        # Retrieve previous conversation messages
        chat_history = get_chat_history(request.session_id)

        # Add previous conversation to the question
        conversation_context = ""

        for message in chat_history:
            conversation_context += (
                f"{message['role']}: {message['content']}\n"
            )

        # Include previous messages when generating the answer
        question = request.message

        if conversation_context:
            question = (
                f"Previous conversation:\n"
                f"{conversation_context}\n"
                f"Current question:\n{request.message}"
            )

        # Generate an answer using the RAG service
        answer = get_rag_response(question)

        # Save the user's message and assistant's response
        save_message(
            request.session_id,
            "user",
            request.message
        )

        save_message(
            request.session_id,
            "assistant",
            answer
        )

        return ChatResponse(
            session_id=request.session_id,
            answer=answer
        )

    except Exception as error:
        print("Chat error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message."
        )
