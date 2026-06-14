from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

class Settings:

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL")

    # Crowd settings
    MAX_PERSONS = int(
        os.getenv("MAX_PERSONS", 5)
    )

    ALERT_COOLDOWN = int(
        os.getenv("ALERT_COOLDOWN", 10)
    )

    # Backend
    BACKEND_HOST = os.getenv(
        "BACKEND_HOST"
    )

    BACKEND_PORT = int(
        os.getenv("BACKEND_PORT", 8000)
    )

# Global settings object
settings = Settings()