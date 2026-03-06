import logging

import pandas as pd
from pathlib import Path
from typing import Tuple

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"task_description", "priority"}
VALID_PRIORITIES = {"high", "low"}


class DataValidationError(Exception):
    pass


def load_csv(filepath: str | Path) -> pd.DataFrame:
    filepath = Path(filepath)

    if not filepath.exists():
        raise FileNotFoundError(f"CSV file not found: {filepath}")

    if not filepath.suffix.lower() == ".csv":
        raise DataValidationError(f"Expected a .csv file, got: {filepath.suffix}")

    df = pd.read_csv(filepath)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise DataValidationError(
            f"Missing required columns: {missing}. "
            f"Found columns: {list(df.columns)}"
        )

    df = df[["task_description", "priority"]].copy()

    # Drop empty rows
    initial_len = len(df)
    df = df.dropna(subset=["task_description", "priority"])
    df = df[df["task_description"].str.strip().astype(bool)]
    df = df[df["priority"].str.strip().astype(bool)]

    dropped = initial_len - len(df)
    if dropped > 0:
        logger.warning("Dropped %d rows with empty values.", dropped)

    if len(df) == 0:
        raise DataValidationError("No valid rows remaining after cleaning.")

    df["priority"] = df["priority"].str.strip().str.lower()

    # Validate priority values
    invalid = df[~df["priority"].isin(VALID_PRIORITIES)]
    if len(invalid) > 0:
        bad_values = invalid["priority"].unique().tolist()
        raise DataValidationError(
            f"Invalid priority values found: {bad_values}. "
            f"Allowed values: {VALID_PRIORITIES}"
        )

    df.reset_index(drop=True, inplace=True)
    logger.info("Loaded %d valid rows from %s.", len(df), filepath.name)
    return df


def get_texts_and_labels(df: pd.DataFrame) -> Tuple[list[str], list[str]]:
    texts = df["task_description"].tolist()
    labels = df["priority"].tolist()
    return texts, labels
