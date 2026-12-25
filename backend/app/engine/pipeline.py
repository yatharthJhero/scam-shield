"""The whole analysis, one step after another. Works without a web server or database."""

import re

from app.engine.combine import combine
from app.engine.extract import extract
from app.engine.job import JobDetails, job_signals
from app.engine.language import detect_language
from app.engine.normalise import normalise
from app.engine.rules import find_text_signals
from app.engine.types import AnalysisResult, Signal
from app.engine.upi import check_upi
from app.engine.urls import check_url

ENGINE_VERSION = "1.0.0"
_MIN_WORDS = 3
MAX_TEXT_LENGTH = 5_000  # longer than any SMS or chat message; the API rejects more


def _has_enough_text(text: str) -> bool:
    words = re.findall(r"[a-z\u0900-\u097f]{2,}", text)
    return len(words) >= _MIN_WORDS


def analyse(text: str, job: JobDetails | None = None) -> AnalysisResult:
    message = normalise(text)
    language = detect_language(text.lower())
    extracted = extract(message)

    signals: list[Signal] = find_text_signals(message)
    url_reports = tuple(check_url(found) for found in extracted.urls)
    seen = {s.id for s in signals}
    for signal in [s for r in url_reports for s in r.signals] + [
        s for u in extracted.upi for s in check_upi(u)
    ]:
        if signal.id not in seen:  # ten bad links are one kind of warning, not ten
            seen.add(signal.id)
            signals.append(signal)

    if job is not None:
        signals.extend(job_signals(job, signals))

    enough = _has_enough_text(message.text) or bool(extracted.urls or extracted.upi)
    verdict = combine(signals, enough)
    return AnalysisResult(
        level=verdict.level,
        scam_type=verdict.scam_type,
        language=language,
        score=verdict.score,
        signals=verdict.signals,
        urls=url_reports,
        upi=extracted.upi,
        engine_version=ENGINE_VERSION,
        model_version=None,
        phones=extracted.phones,
    )


def model_version() -> str | None:
    return None
