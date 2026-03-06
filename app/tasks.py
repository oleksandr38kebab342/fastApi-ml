import csv
import logging
import os
import requests
from datetime import datetime, timezone
from app.celery_app import celery_app

logger = logging.getLogger(__name__)
from app.config import USERS_API_URL, OUTPUT_DIR, CSV_FILENAME


@celery_app.task(bind=True, max_retries=3)
def fetch_and_save_users(self):
    try:
        logger.info("Fetching users from %s", USERS_API_URL)
        response = requests.get(USERS_API_URL, timeout=30)
        response.raise_for_status()
        users = response.json()

        os.makedirs(OUTPUT_DIR, exist_ok=True)

        csv_path = os.path.join(OUTPUT_DIR, CSV_FILENAME)
        with open(csv_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "name", "email"])
            for user in users:
                writer.writerow([user["id"], user["name"], user["email"]])

        logger.info("Saved %d users to %s", len(users), csv_path)
        result = {
            "status": "success",
            "users_count": len(users),
            "file_path": csv_path,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        return result

    except requests.RequestException as exc:
        logger.error("API request failed: %s", exc)
        raise self.retry(exc=exc, countdown=60)
    except Exception as exc:
        logger.error("Unexpected error: %s", exc)
        return {
            "status": "error",
            "error": str(exc),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
