from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from database import Base


class BookingStatus(str, enum.Enum):
    pending   = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"


class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(100), nullable=False)
    email      = Column(String(150), unique=True, index=True, nullable=False)
    hashed_pw  = Column(String(200), nullable=False)
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("Booking", back_populates="user")


class Ticket(Base):
    __tablename__ = "tickets"

    id             = Column(Integer, primary_key=True, index=True)
    flight_number  = Column(String(20), nullable=False)
    airline        = Column(String(100), nullable=False)
    origin         = Column(String(100), nullable=False)
    destination    = Column(String(100), nullable=False)
    departure_time = Column(DateTime, nullable=False)
    arrival_time   = Column(DateTime, nullable=False)
    price          = Column(Float, nullable=False)
    seats_total    = Column(Integer, default=100)
    seats_left     = Column(Integer, default=100)
    is_active      = Column(Boolean, default=True)
    created_at     = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("Booking", back_populates="ticket")


class Tour(Base):
    __tablename__ = "tours"

    id           = Column(Integer, primary_key=True, index=True)
    title        = Column(String(200), nullable=False)
    description  = Column(Text, nullable=True)
    destination  = Column(String(100), nullable=False)
    duration     = Column(Integer, nullable=False)      # days
    price        = Column(Float, nullable=False)
    max_people   = Column(Integer, default=20)
    people_left  = Column(Integer, default=20)
    includes     = Column(Text, nullable=True)           # comma-separated
    image_url    = Column(String(300), nullable=True)
    is_active    = Column(Boolean, default=True)
    created_at   = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("Booking", back_populates="tour")


class Booking(Base):
    __tablename__ = "bookings"

    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey("users.id"), nullable=False)
    ticket_id    = Column(Integer, ForeignKey("tickets.id"), nullable=True)
    tour_id      = Column(Integer, ForeignKey("tours.id"), nullable=True)
    passengers   = Column(Integer, default=1)
    total_price  = Column(Float, nullable=False)
    status       = Column(Enum(BookingStatus), default=BookingStatus.pending)
    created_at   = Column(DateTime, default=datetime.utcnow)

    user   = relationship("User",   back_populates="bookings")
    ticket = relationship("Ticket", back_populates="bookings")
    tour   = relationship("Tour",   back_populates="bookings")


class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(100), nullable=False)
    email      = Column(String(150), nullable=False)
    message    = Column(Text, nullable=False)
    is_read    = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
