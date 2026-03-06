import json
import logging
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.preprocessing import clean_text

logger = logging.getLogger(__name__)

MODEL_DIR = Path(__file__).resolve().parent.parent / "model"
MODEL_PATH = MODEL_DIR / "model.joblib"
METADATA_PATH = MODEL_DIR / "metadata.json"
MAX_DESCRIPTION_LENGTH = 5000


class PredictRequest(BaseModel):
    task_description: str = Field(
        ..., min_length=1, max_length=MAX_DESCRIPTION_LENGTH,
        examples=["Fix critical payment bug"],
    )


class PredictResponse(BaseModel):
    prediction: str
    probability: float


class HealthResponse(BaseModel):
    status: str


class InfoResponse(BaseModel):
    version: str
    trained_at: str
    classes: list[str]
    metrics: dict


app = FastAPI(title="Task Priority Classifier", version="1.0.0")

_model = None
_metadata = None


def get_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise RuntimeError(
                f"Model not found at {MODEL_PATH}. "
                "Run 'python src/train.py --data data/sample_data.csv' first."
            )
        _model = joblib.load(MODEL_PATH)
    return _model


def get_metadata() -> dict:
    global _metadata
    if _metadata is None:
        if METADATA_PATH.exists():
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                _metadata = json.load(f)
        else:
            _metadata = {}
    return _metadata


@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok"}


@app.get("/info", response_model=InfoResponse)
def info():
    meta = get_metadata()
    if not meta:
        raise HTTPException(status_code=404, detail="Model metadata not found.")
    return {
        "version": meta.get("version", "unknown"),
        "trained_at": meta.get("trained_at", "unknown"),
        "classes": meta.get("classes", []),
        "metrics": meta.get("metrics", {}),
    }


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    try:
        model = get_model()
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    description = req.task_description.strip()
    if not description:
        raise HTTPException(status_code=400, detail="task_description must not be empty.")

    # Preprocessing — same as during training
    cleaned = clean_text(description)

    try:
        probs = model.predict_proba([cleaned])[0]
        pred_idx = probs.argmax()
        label = model.classes_[pred_idx]
        probability = float(probs[pred_idx])
    except Exception as e:
        logger.error("Prediction failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Prediction error: {e}")

    logger.info("Predicted '%s' (%.4f) for: %s", label, probability, description[:80])
    return PredictResponse(prediction=label, probability=round(probability, 4))
