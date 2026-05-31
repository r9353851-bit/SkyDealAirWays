from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import ContactCreate, ContactOut
import models

router = APIRouter()


@router.post("/", response_model=ContactOut, status_code=201)
def send_message(data: ContactCreate, db: Session = Depends(get_db)):
    msg = models.ContactMessage(**data.model_dump())
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


@router.get("/", response_model=list[ContactOut])
def get_messages(db: Session = Depends(get_db)):
    return db.query(models.ContactMessage).order_by(models.ContactMessage.created_at.desc()).all()
