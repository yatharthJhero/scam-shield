import logging
import time
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.exc import SQLAlchemyError

from app.core.rate_limit import limit_analyze
from app.db.repository import save_analysis
from app.db.session import new_session
from app.engine.advice import LIMITATIONS, next_steps, summary
from app.engine.job import JobDetails
from app.engine.pipeline import analyse
from app.engine.types import AnalysisResult
from app.schemas.api import (
    AnalysisResponse,
    AnalyzeRequest,
    ExtractedInfo,
    JobRequest,
    Reason,
    UpiInfo,
    UrlInfo,
)

logger = logging.getLogger("scam_shield")
router = APIRouter(tags=["analysis"], dependencies=[Depends(limit_analyze)])


def _build_response(analysis_id: uuid.UUID, result: AnalysisResult, lang: str) -> AnalysisResponse:
    return AnalysisResponse(
        analysis_id=analysis_id,
        risk_level=result.level,
        scam_type=result.scam_type,
        summary=summary(result, lang),
        reasons=[
            Reason(
                id=s.id,
                title=s.title.get(lang),
                explanation=s.explanation.get(lang),
                severity=s.severity,
                start=s.span.start if s.span else None,
                end=s.span.end if s.span else None,
            )
            for s in result.signals
        ],
        extracted=ExtractedInfo(
            urls=[
                UrlInfo(
                    url=u.raw, host=u.host, registered_domain=u.registered_domain,
                    known_site=u.is_official, destination_hidden=u.is_shortener,
                )
                for u in result.urls
            ],
            upi=[
                UpiInfo(
                    kind="payment_link" if u.is_payment_link else "upi_id",
                    payee_address=u.payee_address, payee_name=u.payee_name, amount=u.amount,
                    currency=u.currency, note=u.note, problems=list(u.problems),
                )
                for u in result.upi
            ],
        ),
        next_steps=next_steps(result, lang),
        limitations=LIMITATIONS.get(lang),
        message_language=result.language,
        engine_version=result.engine_version,
        model_version=result.model_version,
    )  # fmt: skip


def _run(text: str, input_type: str, lang: str, job: JobDetails | None = None) -> AnalysisResponse:
    started = time.perf_counter()
    result = analyse(text, job)
    milliseconds = round((time.perf_counter() - started) * 1000)
    analysis_id = uuid.uuid4()
    try:
        with new_session() as db:
            save_analysis(db, analysis_id, input_type, result, milliseconds)
    except SQLAlchemyError as exc:
        # Someone worried about a scam should get an answer even when statistics cannot be saved.
        logger.error("could not save analysis statistics: %s", type(exc).__name__)
    return _build_response(analysis_id, result, lang)


@router.post("/analyze", response_model=AnalysisResponse, summary="Check a message, link or QR content")
def analyze(body: AnalyzeRequest) -> AnalysisResponse:
    """The text is analysed in memory and is never stored or logged. Links are never opened."""
    return _run(body.text, body.input_type, body.language)


@router.post("/analyze/job", response_model=AnalysisResponse, summary="Check a job or internship offer")
def analyze_job(body: JobRequest) -> AnalysisResponse:
    """Uses the offer text together with the optional company, email, salary and fee."""
    job = JobDetails(body.company, body.email, body.monthly_salary, body.fee)
    return _run(body.text, "job", body.language, job)
