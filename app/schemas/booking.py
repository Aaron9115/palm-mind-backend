
from pydantic import BaseModel


class BookingDetails(BaseModel):
    name: str
    email: str
    booking_date: str
    booking_time: str


class BookingResponse(BaseModel):
    message: str
    booking_id: int
    name: str
    email: str
    booking_date: str
    booking_time: str
