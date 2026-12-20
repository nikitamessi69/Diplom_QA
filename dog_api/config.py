"""Settings from environment variables or a local .env file. The API key is never stored in the code."""
import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("DOG_API_URL", "https://api.thedogapi.com/v1/")
API_KEY = os.getenv("DOG_API_KEY", "")
TIMEOUT = float(os.getenv("DOG_API_TIMEOUT", "20"))
