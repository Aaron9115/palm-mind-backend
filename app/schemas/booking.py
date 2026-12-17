
from pydantic import BaseModel


class BookingExtraction(BaseModel):
    booking_requested: bool = False
    name: str | None = None
    email: str | None = None
    booking_date: str | None = None
    booking_time: str | None = None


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
