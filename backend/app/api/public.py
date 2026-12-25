import logging

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.core.rate_limit import limit_analyze, limit_stats
from app.core.redact import redact
from app.db import repository
from app.db.models import Analysis
from app.db.session import get_db
from app.engine.pipeline import ENGINE_VERSION, model_version
from app.schemas.api import FeedbackRequest, FeedbackResponse, HealthResponse, StatsResponse

logger = logging.getLogger("scam_shield")
router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["service"], summary="Is the service up?")
def health(db: Session = Depends(get_db)) -> HealthResponse:
    """Always answers 200 while the process runs, because checking messages works without the database."""
    try:
        db.execute(text("SELECT 1"))
        database_ok = True
    except SQLAlchemyError as exc:
        logger.error("database check failed: %s", type(exc).__name__)
        database_ok = False
    return HealthResponse(
        status="ok" if database_ok else "degraded",
        database="ok" if database_ok else "unavailable",
        engine_version=ENGINE_VERSION,
        model_version=model_version(),
    )


@router.post(
    "/feedback", response_model=FeedbackResponse, status_code=201, tags=["feedback"],
    dependencies=[Depends(limit_analyze)], summary="Say whether a result was correct",
)  # fmt: skip
def feedback(body: FeedbackRequest, db: Session = Depends(get_db)) -> FeedbackResponse:
    """The message is stored only with consent, and only after personal details are removed."""
    if db.get(Analysis, body.analysis_id) is None:
        raise ApiError(404, "analysis_not_found", "We could not find that check. Please run it again.")
    stored = redact(body.message) if body.consent and body.message else None
    try:
        row = repository.add_feedback(db, body.analysis_id, body.verdict, stored or None)
    except IntegrityError as exc:
        db.rollback()
        raise ApiError(409, "already_answered", "You have already given feedback on this check.") from exc
    return FeedbackResponse(id=row.id, stored_text=row.redacted_text)


@router.get(
    "/stats", response_model=StatsResponse, tags=["service"],
    dependencies=[Depends(limit_stats)], summary="Anonymous totals and trends",
)  # fmt: skip
def stats(db: Session = Depends(get_db)) -> StatsResponse:
    return StatsResponse.model_validate(repository.stats(db))
