
import os
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# Base URL for the Flask API (used by CLI)
API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5000")

# OpenFoodFacts API endpoints
OPENFOODFACTS_PRODUCT_URL = os.getenv(
    "OPENFOODFACTS_PRODUCT_URL", 
    "https://world.openfoodfacts.org/api/v0/product/{}.json"
)
OPENFOODFACTS_SEARCH_URL = os.getenv(
    "OPENFOODFACTS_SEARCH_URL",
    "https://world.openfoodfacts.org/cgi/search.pl"
)

# Timeout for external requests (seconds)
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "5"))

# Flask configuration
DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")