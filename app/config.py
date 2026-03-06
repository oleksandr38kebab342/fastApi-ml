import os

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}/0"

CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL

USERS_API_URL = "https://jsonplaceholder.typicode.com/users"

OUTPUT_DIR = os.getenv("OUTPUT_DIR", "/app/data")
CSV_FILENAME = "users.csv"
