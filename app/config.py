import os

MAX_PLACES_PER_PROJECT = 10
ARTIC_BASE_URL = "https://api.artic.edu/api/v1"
ARTIC_REQUEST_TIMEOUT = 10.0
ARTIC_CACHE_TTL_SECONDS = 300  # 5 minutes

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./travel_planner.db")

AUTH_USERNAME = os.getenv("AUTH_USERNAME", "admin")
AUTH_PASSWORD = os.getenv("AUTH_PASSWORD", "secret")
