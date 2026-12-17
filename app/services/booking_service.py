
from sqlalchemy.orm import Session

from app.database.models import Booking
from app.schemas.booking import BookingDetails


def create_booking(
    db: Session,
    booking_details: BookingDetails
) -> Booking:

    # Create a new booking record
    booking = Booking(
        name=booking_details.name,
        email=booking_details.email,
        booking_date=booking_details.booking_date,
        booking_time=booking_details.booking_time
    )

    # Save the booking in the database
    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking
