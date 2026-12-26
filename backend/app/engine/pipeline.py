"""The whole analysis, one step after another. Works without a web server or database."""

import re
from dataclasses import replace

from app.engine.combine import combine
from app.engine.extract import extract
from app.engine.job import JobDetails, job_signals
from app.engine.language import detect_language
from app.engine.model import load_model, model_signal
from app.engine.normalise import normalise
from app.engine.rules import find_text_signals
from app.engine.types import AnalysisResult, Extracted, NormalisedText, Signal, UrlReport
from app.engine.upi import check_upi
from app.engine.urls import check_url

ENGINE_VERSION = "1.1.0"
_MIN_WORDS = 3
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}")
_ASKS_FOR_RESPONSE = re.compile(
    r"\b(?:click|tap|link|reply|respond|whatsapp|telegram|log ?[io]n|sign ?in|call(?! forward)|text|contact|verify|confirm|"
    r"karo|karein|kare|kijiye|bhejo|bheje|bhejiye)\b|लिंक|क्लिक|कॉल(?! फॉरवर्ड)|संपर्क|सम्पर्क|भेजें|भेजिए|भेजो"
)
MAX_TEXT_LENGTH = 5_000  # longer than any SMS or chat message; the API rejects more


def _has_enough_text(text: str) -> bool:
    words = re.findall(r"[a-z\u0900-\u097f]{2,}", text)
    return len(words) >= _MIN_WORDS


def find_rule_signals(
    message: NormalisedText, extracted: Extracted
) -> tuple[list[Signal], tuple[UrlReport, ...]]:
    signals: list[Signal] = find_text_signals(message)
    url_reports = tuple(check_url(found) for found in extracted.urls)
    seen = {s.id for s in signals}
    for signal in [s for r in url_reports for s in r.signals] + [
        s for u in extracted.upi for s in check_upi(u)
    ]:
        if signal.id not in seen:  # ten bad links are one kind of warning, not ten
            seen.add(signal.id)
            signals.append(signal)
    return signals, url_reports


def has_enough_information(message: NormalisedText, extracted: Extracted) -> bool:
    return _has_enough_text(message.text) or bool(extracted.urls or extracted.upi)


def asks_for_response(message: NormalisedText, extracted: Extracted, urls: tuple[UrlReport, ...]) -> bool:
    """Does it want a reply, a call or a click, or give an unofficial way to do so?

    A plain receipt or balance alert does not, however much it sounds like a scam that copies one.
    """
    if _ASKS_FOR_RESPONSE.search(message.text):
        return True
    return bool(extracted.phones or _EMAIL.search(message.text) or any(not u.is_official for u in urls))


def _without_double_highlight(opinion: Signal, others: list[Signal]) -> Signal:
    """When a rule already marks these words, a second mark only cuts the highlight into pieces."""
    span = opinion.span
    taken = span and any(s.span and s.span.start < span.end and span.start < s.span.end for s in others)
    return replace(opinion, span=None) if taken else opinion


def analyse(text: str, job: JobDetails | None = None) -> AnalysisResult:
    message = normalise(text)
    language = detect_language(text.lower())
    extracted = extract(message)
    signals, url_reports = find_rule_signals(message, extracted)

    if job is not None:
        signals.extend(job_signals(job, signals))

    model, probability = load_model(), None
    if model is not None:
        wants_response = asks_for_response(message, extracted, url_reports)
        probability, opinion = model_signal(message, model, wants_response)
        if opinion is not None:
            signals.append(_without_double_highlight(opinion, signals))

    verdict = combine(signals, has_enough_information(message, extracted))
    return AnalysisResult(
        level=verdict.level,
        scam_type=verdict.scam_type,
        language=language,
        score=verdict.score,
        signals=verdict.signals,
        urls=url_reports,
        upi=extracted.upi,
        engine_version=ENGINE_VERSION,
        model_version=model.version if model else None,
        model_probability=probability,
        phones=extracted.phones,
    )


def model_version() -> str | None:
    model = load_model()
    return model.version if model else None
