"""All database queries live here, so the routes stay short."""

import uuid
from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload

from app.core.security import hash_token, new_token
from app.db.models import AdminSession, AdminUser, Analysis, Feedback, utc_now
from app.engine.types import AnalysisResult

TREND_DAYS = 30


def save_analysis(
    db: Session, analysis_id: uuid.UUID, input_type: str, result: AnalysisResult, ms: int
) -> None:
    db.add(
        Analysis(
            id=analysis_id,
            input_type=input_type,
            language=result.language.value,
            risk_level=result.level.value,
            scam_type=result.scam_type.value if result.scam_type else None,
            rule_ids=[s.id for s in result.signals],
            engine_version=result.engine_version,
            model_version=result.model_version,
            processing_ms=ms,
        )
    )
    db.commit()


def add_feedback(db: Session, analysis_id: uuid.UUID, verdict: str, redacted_text: str | None) -> Feedback:
    row = Feedback(
        analysis_id=analysis_id,
        verdict=verdict,
        redacted_text=redacted_text,
        consent_given_at=utc_now() if redacted_text else None,
    )
    db.add(row)
    db.commit()
    return row


def list_feedback(
    db: Session, page: int, page_size: int, status: str | None, verdict: str | None
) -> tuple[list[Feedback], int]:
    filters = []
    if status:
        filters.append(Feedback.status == status)
    if verdict:
        filters.append(Feedback.verdict == verdict)
    total = db.scalar(select(func.count()).select_from(Feedback).where(*filters)) or 0
    rows = db.scalars(
        select(Feedback)
        .where(*filters)
        .options(joinedload(Feedback.analysis))
        .order_by(Feedback.created_at.desc(), Feedback.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return list(rows), total


def _count_by(db: Session, column: object) -> dict[str, int]:
    rows = db.execute(select(column, func.count()).group_by(column))  # type: ignore[call-overload]
    return {str(value): count for value, count in rows if value is not None}


def stats(db: Session) -> dict[str, object]:
    since = utc_now() - timedelta(days=TREND_DAYS)
    day = func.date(Analysis.created_at)
    daily: dict[str, Counter[str]] = {}
    for date, level, count in db.execute(
        select(day, Analysis.risk_level, func.count())
        .where(Analysis.created_at >= since)
        .group_by(day, Analysis.risk_level)
    ):
        daily.setdefault(str(date), Counter())[level] = count
    return {
        "total_checks": db.scalar(select(func.count()).select_from(Analysis)) or 0,
        "by_risk_level": _count_by(db, Analysis.risk_level),
        "by_scam_type": _count_by(db, Analysis.scam_type),
        "by_language": _count_by(db, Analysis.language),
        "feedback": _count_by(db, Feedback.verdict),
        "daily": [
            {"date": date, "total": sum(c.values()), "warned": c["high"] + c["suspicious"]}
            for date, c in sorted(daily.items())
        ],
    }


def find_admin(db: Session, username: str) -> AdminUser | None:
    return db.scalar(select(AdminUser).where(AdminUser.username == username))


def open_session(db: Session, admin: AdminUser, hours: int) -> tuple[str, str]:
    """Return (session token, CSRF token). Only the hash of the session token is stored."""
    db.execute(delete(AdminSession).where(AdminSession.expires_at < utc_now()))
    token, csrf = new_token(), new_token()
    db.add(
        AdminSession(
            token_hash=hash_token(token),
            admin_id=admin.id,
            csrf_token=csrf,
            expires_at=utc_now() + timedelta(hours=hours),
        )
    )
    db.commit()
    return token, csrf


def find_session(db: Session, token: str) -> AdminSession | None:
    row = db.get(AdminSession, hash_token(token))
    if row is None:
        return None
    expires = (
        row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=UTC)
    )  # SQLite drops the zone
    return row if expires > datetime.now(UTC) else None


def close_session(db: Session, token: str) -> None:
    db.execute(delete(AdminSession).where(AdminSession.token_hash == hash_token(token)))
    db.commit()
