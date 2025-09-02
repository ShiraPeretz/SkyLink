from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel
from .database import SessionLocal
from .models import User
from passlib.context import CryptContext

router = APIRouter(tags=["auth"])

# 🔹 קונטקסט עם bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 🔹 OAuth2 scheme – הטוקן יעבור ב־Authorization header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# === Schemas ===
class RegisterRequest(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

# === DB helper ===
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# === Register ===
@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed_pw = pwd_context.hash(data.password)
    user = User(username=data.username, password_hash=hashed_pw, role="user")
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message": "User registered successfully", "user_id": user.id}

# === Login ===
@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not pwd_context.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # פה הטוקן הפשוט שלנו – במקום JWT, נשמור רק username
    token = f"token-{user.username}"
    return {
        "token": token,
        "user": {"id": user.id, "username": user.username, "role": user.role}
    }

# === Helper: get current user from token ===
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if not token.startswith("token-"):
        raise HTTPException(status_code=401, detail="Invalid token")

    username = token.replace("token-", "")
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
