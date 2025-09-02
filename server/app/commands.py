from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, database

router = APIRouter(prefix="/commands")

def get_db():
    db = Session(database.engine)
    try:
        yield db
    finally:
        db.close()

@router.post("/book")
def book_flight(user_id: int, flight_id: int, db: Session = Depends(get_db)):
    flight = db.query(models.Flight).filter_by(id=flight_id).first()
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found")

    booking = models.Booking(user_id=user_id, flight_id=flight_id, status="confirmed")
    db.add(booking)
    db.commit()
    db.refresh(booking)

    return {
        "message": "Flight booked successfully",
        "booking_id": booking.id,
        "flight_id": flight.id,
        "user_id": user_id
    }

@router.post("/cancel")
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(models.Booking).filter_by(id=booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    booking.status = "cancelled"
    db.commit()
    return {"message": "Booking cancelled", "booking_id": booking.id}
