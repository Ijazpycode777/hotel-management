import os
from dotenv import load_dotenv

load_dotenv()


# Resolve the project directory to place the DB file alongside app.py
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    ENCRYPTION_KEY = os.environ.get(
        "ENCRYPTION_KEY",
        "dGVzdC1lbmNyeXB0aW9uLWtleS1mb3ItaG90ZWwtbWFuYWdlbWVudA==",
    )
    # Use our own SQLite DB with absolute path to avoid env conflicts
    _db_file = os.path.join(_BASE_DIR, "hotel_management.db")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + _db_file
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = 86400  # 24 hours
