from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from database import get_db
from schemas import TicketCreate, TicketOut
import models

router = APIRouter()


@router.get("/", response_model=list[TicketOut])
def get_tickets(
    origin:      Optional[str] = Query(None, description="Город отправления"),
    destination: Optional[str] = Query(None, description="Город назначения"),
    date:        Optional[str] = Query(None, description="Дата вылета (YYYY-MM-DD)"),
    max_price:   Optional[float] = Query(None, description="Максимальная цена"),
    min_seats:   Optional[int]  = Query(1,    description="Минимум свободных мест"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    q = db.query(models.Ticket).filter(models.Ticket.is_active == True)

    if origin:
        q = q.filter(models.Ticket.origin.ilike(f"%{origin}%"))
    if destination:
        q = q.filter(models.Ticket.destination.ilike(f"%{destination}%"))
    if date:
        day_start = datetime.strptime(date, "%Y-%m-%d")
        day_end   = day_start.replace(hour=23, minute=59, second=59)
        q = q.filter(models.Ticket.departure_time.between(day_start, day_end))
    if max_price:
        q = q.filter(models.Ticket.price <= max_price)
    if min_seats:
        q = q.filter(models.Ticket.seats_left >= min_seats)

    return q.order_by(models.Ticket.departure_time).offset(skip).limit(limit).all()


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")
    return ticket


@router.post("/", response_model=TicketOut, status_code=201)
def create_ticket(data: TicketCreate, db: Session = Depends(get_db)):
    ticket = models.Ticket(**data.model_dump(), seats_left=data.seats_total)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")
    ticket.is_active = False
    db.commit()
