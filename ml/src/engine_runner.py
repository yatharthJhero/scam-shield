"""Run the real rules engine over many messages, using a few processes."""

from concurrent.futures import ProcessPoolExecutor
from typing import Any

import common  # noqa: F401 (adds the backend to the import path)
from app.engine.combine import combine
from app.engine.extract import extract
from app.engine.model import TITLE, TextModel, only_supports, tokenise
from app.engine.normalise import normalise
from app.engine.pipeline import asks_for_response, find_rule_signals, has_enough_information
from app.engine.types import RiskLevel, Signal, Verdict

FLAGGED = (RiskLevel.HIGH, RiskLevel.SUSPICIOUS)
Prepared = tuple[list[Signal], bool, list[str], bool]


def prepare_one(text: str) -> Prepared:
    message = normalise(text)
    extracted = extract(message)
    signals, urls = find_rule_signals(message, extracted)
    values = [t.value for t in tokenise(message)]
    return (
        signals,
        has_enough_information(message, extracted),
        values,
        asks_for_response(message, extracted, urls),
    )


def prepare_all(rows: list[dict[str, Any]], workers: int = 4) -> list[Prepared]:
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(prepare_one, [r["text"] for r in rows], chunksize=100))


def verdict(prepared: Prepared, points: int = 0) -> Verdict:
    """The same decision the API makes, given how many points the model adds."""
    signals, enough, _, wants_response = prepared
    extra = (
        [
            Signal(
                "wording_model",
                "model",
                points,
                TITLE,
                TITLE,
                supporting=only_supports(points, wants_response),
            )
        ]
        if points
        else []
    )
    return combine(signals + extra, enough)


def points_for(model: TextModel, values: list[str], probability: float, min_words: int) -> int:
    enough = sum(not v.startswith("<") for v in values) >= min_words
    return model.points(probability) if enough else 0
