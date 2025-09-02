from sqlalchemy.orm import Session
from app.database import engine, Base, SessionLocal
from app.models import User
from passlib.context import CryptContext

# יצירת קונטקסט להצפנה עם bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# יצירת טבלאות
Base.metadata.drop_all(bind=engine)  # מוחק את כל הטבלאות הקיימות
Base.metadata.create_all(bind=engine)

def seed_users():
    db: Session = SessionLocal()

    # יצירת משתמש מנהל
    manager = User(
        username="manager",
        password_hash=pwd_context.hash("manager123"),
        role="manager"
    )
    # יצירת משתמש רגיל
    user = User(
        username="user",
        password_hash=pwd_context.hash("user123"),
        role="user"
    )

    db.add(manager)
    db.add(user)
    db.commit()
    db.close()
    print("✅ Users created: manager/manager123, user/user123")

if __name__ == "__main__":
    seed_users()
