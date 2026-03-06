import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_loader import load_csv, get_texts_and_labels
from src.preprocessing import clean_texts

logger = logging.getLogger(__name__)


def build_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            stop_words="english",
        )),
        ("clf", LogisticRegression(
            max_iter=1000,
            random_state=42,
        )),
    ])


def train_model(data_path: str, output_dir: str, test_size: float = 0.2) -> dict:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    logger.info("Loading data...")
    df = load_csv(data_path)
    texts, labels = get_texts_and_labels(df)
    texts = clean_texts(texts)

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=test_size, random_state=42, stratify=labels
    )
    logger.info("Train: %d, Test: %d", len(X_train), len(X_test))

    # Train
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    # Evaluate
    y_pred = pipeline.predict(X_test)
    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, pos_label="high", zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, pos_label="high", zero_division=0), 4),
    }

    logger.info("Classification Report:\n%s", classification_report(y_test, y_pred))
    logger.info("Accuracy: %s | Precision: %s | Recall: %s",
                metrics['accuracy'], metrics['precision'], metrics['recall'])

    # Save model
    model_path = out_path / "model.joblib"
    joblib.dump(pipeline, model_path)
    logger.info("Model saved to: %s", model_path)

    # Save metadata
    metadata = {
        "version": "1.0.0",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "data_file": str(data_path),
        "train_size": len(X_train),
        "test_size": len(X_test),
        "test_split": test_size,
        "classes": sorted(pipeline.classes_.tolist()),
        "metrics": metrics,
        "pipeline_steps": [step[0] for step in pipeline.steps],
    }

    metadata_path = out_path / "metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    logger.info("Metadata saved to: %s", metadata_path)

    return metrics


def main():
    parser = argparse.ArgumentParser(description="Train task priority classifier.")
    parser.add_argument("--data", type=str, required=True)
    parser.add_argument("--out", type=str, default="model/")
    parser.add_argument("--test-size", type=float, default=0.2)
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    train_model(args.data, args.out, args.test_size)


if __name__ == "__main__":
    main()
