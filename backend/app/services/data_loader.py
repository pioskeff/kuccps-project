from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
EXTRACTED_DIR = ROOT / "data" / "extracted"


@lru_cache(maxsize=1)
def load_degree_programmes() -> list[dict[str, Any]]:
    path = EXTRACTED_DIR / "degree_programmes_2025.json"
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_diploma_requirement_blocks() -> list[dict[str, Any]]:
    path = EXTRACTED_DIR / "diploma_requirement_blocks.json"
    return json.loads(path.read_text(encoding="utf-8"))


def search_text_matches(row: dict[str, Any], query: str | None) -> bool:
    if not query:
        return True
    needle = query.casefold()
    values = [
        row.get("programme_code"),
        row.get("institution_name"),
        row.get("programme_name"),
        row.get("category"),
    ]
    return any(needle in str(value).casefold() for value in values if value)


def find_degree_programme(programme_code: str) -> dict[str, Any] | None:
    code = programme_code.casefold()
    for row in load_degree_programmes():
        if str(row.get("programme_code", "")).casefold() == code:
            return row
    return None
