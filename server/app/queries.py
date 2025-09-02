from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from .database import SessionLocal
from .models import Flight, Booking, User
from app.services.weather_service import WeatherService
from app.services.amadeus_service import AmadeusService
from app.auth import get_current_user
import requests, os
from datetime import datetime

router = APIRouter(prefix="/queries", tags=["queries"])

# ---- Database helper ----
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---- Services ----
weather_service = WeatherService()
amadeus_service = AmadeusService()

# ---- Weather ----
@router.get("/weather/{city}")
def get_weather(city: str):
    return weather_service.get_weather(city)

# ---- Amadeus Config ----
AMADEUS_CLIENT_ID = os.getenv("AMADEUS_CLIENT_ID", "<PUT-YOUR-CLIENT-ID>")
AMADEUS_CLIENT_SECRET = os.getenv("AMADEUS_CLIENT_SECRET", "<PUT-YOUR-CLIENT-SECRET>")
AMADEUS_AUTH_URL = "https://test.api.amadeus.com/v1/security/oauth2/token"
AMADEUS_FLIGHTS_URL = "https://test.api.amadeus.com/v2/shopping/flight-offers"

def get_amadeus_token():
    """Fetch access token from Amadeus"""
    resp = requests.post(
        AMADEUS_AUTH_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": AMADEUS_CLIENT_ID,
            "client_secret": AMADEUS_CLIENT_SECRET,
        },
        timeout=10,
    )
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail=f"Amadeus Auth failed: {resp.text}")
    return resp.json()["access_token"]

# ---- Flights (קריאה ישירה ל־Amadeus) ----
@router.get("/flights_amadeus")
def get_flights_amadeus(
    origin: str = Query(..., description="Origin airport code, e.g. TLV"),
    dest: str = Query(..., description="Destination airport code, e.g. FCO"),
    date: str = Query(..., description="Departure date YYYY-MM-DD"),
    adults: int = 1,
):
    token = get_amadeus_token()
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "originLocationCode": origin.upper(),
        "destinationLocationCode": dest.upper(),
        "departureDate": date,
        "adults": adults,
        "currencyCode": "EUR",
        "max": 5,
    }

    resp = requests.get(AMADEUS_FLIGHTS_URL, headers=headers, params=params, timeout=15)
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail=f"Amadeus error: {resp.text}")

    data = resp.json()
    offers = []
    for offer in data.get("data", []):
        price = offer["price"]["total"]
        segments = offer["itineraries"][0]["segments"]
        first = segments[0]
        last = segments[-1]
        offers.append({
            "airline": first["carrierCode"],
            "origin": first["departure"]["iataCode"],
            "dest": last["arrival"]["iataCode"],
            "date": first["departure"]["at"].split("T")[0],
            "price": price,
        })

    return {"flights": offers}

# ---- Bookings ----
@router.post("/bookings")
def create_booking(flight_id: str = None,
                   db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    if not flight_id:
        raise HTTPException(status_code=400, detail="Missing flight_id")

    booking = Booking(user_id=current_user.id, flight_id=flight_id, status="active")
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return {"booking_id": booking.id, "user_id": current_user.id}

@router.get("/bookings/me")
def get_my_bookings(db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    bookings = db.query(Booking).filter(Booking.user_id == current_user.id).all()
    return {
        "user": current_user.username,
        "bookings": [
            {"id": b.id, "flight_id": b.flight_id, "status": b.status} for b in bookings
        ]
    }

@router.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int,
                   db: Session = Depends(get_db),
                   current_user: User = Depends(get_current_user)):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found for this user")

    booking.status = "cancelled"
    db.commit()
    return {"message": "Booking cancelled", "booking_id": booking_id}

# ---- Manager stats ----
@router.get("/manager/stats")
def get_manager_stats(db: Session = Depends(get_db),
                      current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Forbidden: manager role required")

    flights_count = db.query(Flight).count()
    bookings_count = db.query(Booking).count()
    users_count = db.query(User).count()

    bookings_status = db.query(Booking.status, func.count(Booking.id)) \
        .group_by(Booking.status).all()
    bookings_by_status = {status: count for status, count in bookings_status}

    return {
        "flights_count": flights_count,
        "bookings_count": bookings_count,
        "users_count": users_count,
        "bookings_by_status": bookings_by_status,
    }

# ---- Flights (דרך AmadeusService wrapper) ----
@router.get("/flights")
def get_flights(origin: str, dest: str, date: str, adults: int = 1):
    try:
        # המרת פורמט תאריך אם צריך (dd.mm.yyyy -> yyyy-mm-dd)
        if "." in date:
            date = datetime.strptime(date, "%d.%m.%Y").strftime("%Y-%m-%d")

        flights = amadeus_service.search_flights(origin, dest, date, adults)
        return {"flights": flights}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Flight search failed: {str(e)}")

# ---- Users (manager only) ----
@router.get("/users")
def get_users(db: Session = Depends(get_db),
              current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Forbidden: manager role required")

    users = db.query(User).all()
    return {
        "users": [
            {"id": u.id, "username": u.username, "role": u.role}
            for u in users
        ]
    }

@router.delete("/users/{user_id}")
def delete_user(user_id: int,
                db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Forbidden: manager role required")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    return {"message": f"User {user.username} deleted successfully", "user_id": user_id}

@router.put("/users/{user_id}/role")
def update_user_role(user_id: int,
                     role: str,
                     db: Session = Depends(get_db),
                     current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Forbidden: manager role required")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if role not in ["user", "manager"]:
        raise HTTPException(status_code=400, detail="Invalid role")

    user.role = role
    db.commit()
    return {"message": "Role updated", "user_id": user.id, "new_role": user.role}
