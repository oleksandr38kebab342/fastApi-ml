from fastapi import FastAPI
from fastapi.responses import JSONResponse, FileResponse
from celery.result import AsyncResult
import os

from app.celery_app import celery_app
from app.tasks import fetch_and_save_users
from app.config import OUTPUT_DIR, CSV_FILENAME

app = FastAPI(title="Users API Integration")


@app.get("/")
async def root():
    return {
        "message": "Users API Integration Service",
        "endpoints": {
            "trigger_task": "POST /fetch-users",
            "task_status": "GET /task/{task_id}",
            "download_csv": "GET /download-csv",
            "health": "GET /health"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/fetch-users")
async def trigger_fetch_users():
    task = fetch_and_save_users.delay()
    return {
        "message": "Task started",
        "task_id": task.id,
        "status_url": f"/task/{task.id}"
    }


@app.get("/task/{task_id}")
async def get_task_status(task_id: str):
    result = AsyncResult(task_id, app=celery_app)
    
    response = {
        "task_id": task_id,
        "status": result.status,
    }
    
    if result.ready():
        response["result"] = result.result
    
    return response


@app.get("/download-csv")
async def download_csv():
    csv_path = os.path.join(OUTPUT_DIR, CSV_FILENAME)
    
    if not os.path.exists(csv_path):
        return JSONResponse(
            status_code=404,
            content={"error": "CSV file not found. Please trigger fetch-users first."}
        )
    
    return FileResponse(
        path=csv_path,
        filename=CSV_FILENAME,
        media_type="text/csv"
    )
