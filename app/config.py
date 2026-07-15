import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Load .env variables manually if .env file exists
env_file = os.path.join(BASE_DIR, '..', '.env')
if os.path.exists(env_file):
    with open(env_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                # Remove optional surrounding quotes
                key = key.strip()
                value = value.strip().strip("'").strip('"')
                os.environ[key] = value

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'luxury_secret_key_12345_hotel_reservation')
    SECURITY_PASSWORD_SALT = os.environ.get('SECURITY_PASSWORD_SALT', 'vespera_salt_2026_luxury')

    # Default to SQLite; override with DATABASE_URL env var for MySQL/PostgreSQL
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(BASE_DIR, '..', 'hotel_reservation.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload configurations
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB limit

    # Allowed image formats
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

    # Flask-Mail configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ('true', '1', 'yes')
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'false').lower() in ('true', '1', 'yes')
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', None)
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', None)
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@vesperacollection.com')

    # Admin email for inquiries
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@hotel.com')

    # Remember Me cookie duration
    REMEMBER_COOKIE_DURATION = timedelta(days=30)

    # Password reset token expiry (seconds)
    RESET_TOKEN_MAX_AGE = 1800  # 30 minutes
