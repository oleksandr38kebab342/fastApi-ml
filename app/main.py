from fastapi import FastAPI
from app.routers.tasks import router as tasks_router

app = FastAPI(title="Task Service", version="1.0.0")
app.include_router(tasks_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
