import os
from dotenv import load_dotenv

load_dotenv()  # טוען משתנים מתוך .env

DB_URL = os.getenv("DB_URL")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")


if not DB_URL:
    raise ValueError("❌ Missing DB_URL in .env")

if not OPENWEATHER_API_KEY:
    raise ValueError("❌ Missing OPENWEATHER_API_KEY in .env")
