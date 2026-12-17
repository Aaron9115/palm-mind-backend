
from sqlalchemy.orm import Session

from app.database.models import Booking
from app.schemas.booking import BookingDetails, BookingExtraction


def get_missing_booking_fields(
    booking_details: BookingExtraction
) -> list[str]:

    missing_fields = []

    if not booking_details.name:
        missing_fields.append("name")

    if not booking_details.email:
        missing_fields.append("email")

    if not booking_details.booking_date:
        missing_fields.append("date")

    if not booking_details.booking_time:
        missing_fields.append("time")

    return missing_fields


def get_existing_booking(
    db: Session,
    session_id: str
) -> Booking | None:

    return db.query(Booking).filter(
        Booking.session_id == session_id
    ).first()


def create_booking(
    db: Session,
    session_id: str,
    booking_details: BookingDetails
) -> Booking:

    existing_booking = get_existing_booking(db, session_id)

    if existing_booking:
        return existing_booking

    booking = Booking(
        session_id=session_id,
        name=booking_details.name,
        email=booking_details.email,
        booking_date=booking_details.booking_date,
        booking_time=booking_details.booking_time
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking
