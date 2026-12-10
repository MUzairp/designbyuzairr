
import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "development-only-change-this")

    # Hosted PostgreSQL connection
    DATABASE_URL = os.environ.get("DATABASE_URL", "")

    # Temporary upload storage on Vercel
    UPLOAD_FOLDER = os.environ.get(
        "UPLOAD_FOLDER",
        "/tmp/private_uploads" if os.environ.get("VERCEL") else "private_uploads"
    )

    MAX_CONTENT_LENGTH = 25 * 1024 * 1024

    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH", "")

    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "")
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
