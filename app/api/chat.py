
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.booking import BookingDetails

from app.database.connection import get_db

from app.services.rag_service import get_rag_response
from app.services.memory_service import (
    save_message,
    get_chat_history
)
from app.services.llm_service import extract_booking_details
from app.services.booking_service import (
    get_missing_booking_fields,
    get_existing_booking,
    create_booking
)


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    try:
        # Check whether this session already has a booking
        existing_booking = get_existing_booking(
            db,
            request.session_id
        )

        if existing_booking:
            answer = (
                "Your interview booking has already been confirmed.\n\n"
                f"Name: {existing_booking.name}\n"
                f"Email: {existing_booking.email}\n"
                f"Date: {existing_booking.booking_date}\n"
                f"Time: {existing_booking.booking_time}\n"
                f"Booking ID: {existing_booking.id}"
            )

        else:
            # Get previous conversation from Redis
            chat_history = get_chat_history(request.session_id)

            conversation = ""

            for message in chat_history:
                conversation += (
                    f"{message['role']}: {message['content']}\n"
                )

            conversation += f"user: {request.message}"

            # Check whether the user wants to book an interview
            booking_extraction = extract_booking_details(
                conversation
            )

            if booking_extraction.booking_requested:

                missing_fields = get_missing_booking_fields(
                    booking_extraction
                )

                if missing_fields:
                    missing_text = ", ".join(missing_fields)

                    answer = (
                        "I'd be happy to help you schedule an interview. "
                        f"Could you please provide your {missing_text}?"
                    )

                else:
                    booking_details = BookingDetails(
                        name=booking_extraction.name,
                        email=booking_extraction.email,
                        booking_date=booking_extraction.booking_date,
                        booking_time=booking_extraction.booking_time
                    )

                    booking = create_booking(
                        db,
                        request.session_id,
                        booking_details
                    )

                    answer = (
                        "Your interview booking has been confirmed!\n\n"
                        f"Name: {booking.name}\n"
                        f"Email: {booking.email}\n"
                        f"Date: {booking.booking_date}\n"
                        f"Time: {booking.booking_time}\n"
                        f"Booking ID: {booking.id}"
                    )

            else:
                answer = get_rag_response(request.message)

        # Save the conversation in Redis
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
        db.rollback()
        print("Chat error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message."
        )
