from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from typing import Optional
from models import BookingStatus


# ─── AUTH ────────────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_length(cls, v):
        if len(v) < 6:
            raise ValueError("Пароль должен содержать минимум 6 символов")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ─── TICKETS ─────────────────────────────────────────────────────────────────

class TicketCreate(BaseModel):
    flight_number: str
    airline: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    price: float
    seats_total: int = 100


class TicketOut(BaseModel):
    id: int
    flight_number: str
    airline: str
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    price: float
    seats_total: int
    seats_left: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── TOURS ───────────────────────────────────────────────────────────────────

class TourCreate(BaseModel):
    title: str
    description: Optional[str] = None
    destination: str
    duration: int
    price: float
    max_people: int = 20
    includes: Optional[str] = None
    image_url: Optional[str] = None


class TourOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    destination: str
    duration: int
    price: float
    max_people: int
    people_left: int
    includes: Optional[str]
    image_url: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── BOOKINGS ────────────────────────────────────────────────────────────────

class BookingCreate(BaseModel):
    ticket_id: Optional[int] = None
    tour_id: Optional[int] = None
    passengers: int = 1

    @field_validator("passengers")
    @classmethod
    def check_passengers(cls, v):
        if v < 1:
            raise ValueError("Минимум 1 пассажир")
        return v


class BookingOut(BaseModel):
    id: int
    user_id: int
    ticket_id: Optional[int]
    tour_id: Optional[int]
    passengers: int
    total_price: float
    status: BookingStatus
    created_at: datetime

    model_config = {"from_attributes": True}


class BookingStatusUpdate(BaseModel):
    status: BookingStatus


# ─── CONTACT ─────────────────────────────────────────────────────────────────

class ContactCreate(BaseModel):
    name: str
    email: EmailStr
    message: str


class ContactOut(BaseModel):
    id: int
    name: str
    email: str
    message: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}
