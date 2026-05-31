from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from schemas import TourCreate, TourOut
import models

router = APIRouter()


@router.get("/", response_model=list[TourOut])
def get_tours(
    destination: Optional[str]   = Query(None),
    max_price:   Optional[float] = Query(None),
    max_days:    Optional[int]   = Query(None, description="Максимум дней"),
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    q = db.query(models.Tour).filter(models.Tour.is_active == True)

    if destination:
        q = q.filter(models.Tour.destination.ilike(f"%{destination}%"))
    if max_price:
        q = q.filter(models.Tour.price <= max_price)
    if max_days:
        q = q.filter(models.Tour.duration <= max_days)

    return q.order_by(models.Tour.price).offset(skip).limit(limit).all()


@router.get("/{tour_id}", response_model=TourOut)
def get_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.query(models.Tour).filter(models.Tour.id == tour_id).first()
    if not tour:
        raise HTTPException(status_code=404, detail="Тур не найден")
    return tour


@router.post("/", response_model=TourOut, status_code=201)
def create_tour(data: TourCreate, db: Session = Depends(get_db)):
    tour = models.Tour(**data.model_dump(), people_left=data.max_people)
    db.add(tour)
    db.commit()
    db.refresh(tour)
    return tour


@router.put("/{tour_id}", response_model=TourOut)
def update_tour(tour_id: int, data: TourCreate, db: Session = Depends(get_db)):
    tour = db.query(models.Tour).filter(models.Tour.id == tour_id).first()
    if not tour:
        raise HTTPException(status_code=404, detail="Тур не найден")
    for key, val in data.model_dump().items():
        setattr(tour, key, val)
    db.commit()
    db.refresh(tour)
    return tour


@router.delete("/{tour_id}", status_code=204)
def delete_tour(tour_id: int, db: Session = Depends(get_db)):
    tour = db.query(models.Tour).filter(models.Tour.id == tour_id).first()
    if not tour:
        raise HTTPException(status_code=404, detail="Тур не найден")
    tour.is_active = False
    db.commit()
