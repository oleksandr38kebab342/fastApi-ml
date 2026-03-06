import re
from typing import List


def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""

    text = text.strip().lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_texts(texts: List[str]) -> List[str]:
    return [clean_text(t) for t in texts]
