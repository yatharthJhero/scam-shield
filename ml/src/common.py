"""Paths and small helpers shared by the ML scripts."""

import json
import sys
from pathlib import Path
from typing import Any

ML = Path(__file__).resolve().parents[1]
RAW, PROCESSED, DATA, REPORTS = ML / "data/raw", ML / "data/processed", ML / "data", ML / "reports"
DATASET = PROCESSED / "dataset.jsonl"
SEED = 20261225

sys.path.insert(0, str(ML.parent / "backend"))  # the scripts reuse the real engine


def read_dataset() -> list[dict[str, Any]]:
    with DATASET.open(encoding="utf-8") as file:
        return [json.loads(line) for line in file]


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
