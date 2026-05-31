from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas import BookingCreate, BookingOut, BookingStatusUpdate
from auth_utils import get_current_user
import models

router = APIRouter()


@router.post("/", response_model=BookingOut, status_code=201)
def create_booking(
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not data.ticket_id and not data.tour_id:
        raise HTTPException(status_code=400, detail="Укажите ticket_id или tour_id")

    total_price = 0.0

    if data.ticket_id:
        ticket = db.query(models.Ticket).filter(models.Ticket.id == data.ticket_id).first()
        if not ticket or not ticket.is_active:
            raise HTTPException(status_code=404, detail="Билет не найден")
        if ticket.seats_left < data.passengers:
            raise HTTPException(status_code=400, detail=f"Недостаточно мест. Осталось: {ticket.seats_left}")
        ticket.seats_left -= data.passengers
        total_price = ticket.price * data.passengers

    if data.tour_id:
        tour = db.query(models.Tour).filter(models.Tour.id == data.tour_id).first()
        if not tour or not tour.is_active:
            raise HTTPException(status_code=404, detail="Тур не найден")
        if tour.people_left < data.passengers:
            raise HTTPException(status_code=400, detail=f"Недостаточно мест. Осталось: {tour.people_left}")
        tour.people_left -= data.passengers
        total_price = tour.price * data.passengers

    booking = models.Booking(
        user_id=current_user.id,
        ticket_id=data.ticket_id,
        tour_id=data.tour_id,
        passengers=data.passengers,
        total_price=total_price,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.get("/my", response_model=list[BookingOut])
def my_bookings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Booking)
        .filter(models.Booking.user_id == current_user.id)
        .order_by(models.Booking.created_at.desc())
        .all()
    )


@router.get("/{booking_id}", response_model=BookingOut)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = db.query(models.Booking).filter(
        models.Booking.id == booking_id,
        models.Booking.user_id == current_user.id,
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Бронирование не найдено")
    return booking


@router.patch("/{booking_id}/status", response_model=BookingOut)
def update_status(
    booking_id: int,
    data: BookingStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    booking = db.query(models.Booking).filter(
        models.Booking.id == booking_id,
        models.Booking.user_id == current_user.id,
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Бронирование не найдено")

    # Restore seats if cancelling
    if data.status == "cancelled" and booking.status != "cancelled":
        if booking.ticket_id:
            booking.ticket.seats_left += booking.passengers
        if booking.tour_id:
            booking.tour.people_left += booking.passengers

    booking.status = data.status
    db.commit()
    db.refresh(booking)
    return booking
