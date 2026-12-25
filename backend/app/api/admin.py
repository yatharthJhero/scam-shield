import secrets
import uuid
from typing import Literal

from fastapi import APIRouter, Cookie, Depends, Header, Query, Request, Response
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ApiError
from app.core.rate_limit import limit_login
from app.core.security import CSRF_COOKIE, CSRF_HEADER, SESSION_COOKIE, verify_password
from app.db import repository
from app.db.models import AdminSession, AdminUser, Feedback
from app.db.session import get_db
from app.schemas.api import (
    AdminFeedbackItem,
    AdminFeedbackPage,
    AdminInfo,
    FeedbackUpdate,
    LoginRequest,
    ReviewStatus,
)


def private_response(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store, private"


router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(private_response)])


def check_origin(request: Request) -> None:
    """Browsers always send Origin on POST and PATCH, so another website is refused here."""
    origin = request.headers.get("origin")
    if origin is not None and origin.rstrip("/") not in get_settings().origins:
        raise ApiError(403, "wrong_origin", "This request came from a website that is not allowed.")


def current_session(
    db: Session = Depends(get_db), token: str | None = Cookie(None, alias=SESSION_COOKIE)
) -> AdminSession:
    session = repository.find_session(db, token) if token else None
    if session is None:
        raise ApiError(401, "not_logged_in", "Please log in.")
    return session


def csrf_checked_session(
    session: AdminSession = Depends(current_session),
    csrf: str | None = Header(None, alias=CSRF_HEADER),
    _: None = Depends(check_origin),
) -> AdminSession:
    if not csrf or not secrets.compare_digest(csrf.encode(), session.csrf_token.encode()):
        raise ApiError(403, "csrf_failed", "Your session could not be confirmed. Please reload the page.")
    return session


@router.post("/login", response_model=AdminInfo, dependencies=[Depends(limit_login), Depends(check_origin)])
def login(body: LoginRequest, response: Response, db: Session = Depends(get_db)) -> AdminInfo:
    admin = repository.find_admin(db, body.username)
    if not verify_password(body.password, admin.password_hash if admin else None) or admin is None:
        raise ApiError(401, "wrong_login", "The username or password is not correct.")
    settings = get_settings()
    token, csrf = repository.open_session(db, admin, settings.session_hours)
    # Admin pages reach the API through the website's own address (see frontend/next.config.ts),
    # so these are first-party cookies and SameSite=Strict works across the two hosts.
    for name, value, http_only in ((SESSION_COOKIE, token, True), (CSRF_COOKIE, csrf, False)):
        response.set_cookie(
            name, value, max_age=settings.session_hours * 3600, httponly=http_only,
            secure=settings.secure_cookies, samesite="strict", path="/",
        )  # fmt: skip
    return AdminInfo(username=admin.username)


@router.post("/logout", status_code=204)
def logout(
    response: Response,
    session: AdminSession = Depends(csrf_checked_session),
    token: str = Cookie(alias=SESSION_COOKIE),
    db: Session = Depends(get_db),
) -> None:
    repository.close_session(db, token)
    for name in (SESSION_COOKIE, CSRF_COOKIE):
        response.delete_cookie(name, path="/")


@router.get("/me", response_model=AdminInfo)
def me(session: AdminSession = Depends(current_session), db: Session = Depends(get_db)) -> AdminInfo:
    admin = db.get(AdminUser, session.admin_id)
    if admin is None:
        raise ApiError(401, "not_logged_in", "Please log in.")
    return AdminInfo(username=admin.username)


def _item(row: Feedback) -> AdminFeedbackItem:
    return AdminFeedbackItem(
        id=row.id, analysis_id=row.analysis_id, verdict=row.verdict, redacted_text=row.redacted_text,
        status=row.status, created_at=row.created_at, risk_level=row.analysis.risk_level,
        scam_type=row.analysis.scam_type, rule_ids=row.analysis.rule_ids,
    )  # fmt: skip


@router.get("/feedback", response_model=AdminFeedbackPage, dependencies=[Depends(current_session)])
def list_feedback(
    page: int = Query(1, ge=1, le=10_000),
    page_size: int = Query(20, ge=1, le=100),
    status: ReviewStatus | None = None,
    verdict: Literal["correct", "incorrect"] | None = None,
    db: Session = Depends(get_db),
) -> AdminFeedbackPage:
    rows, total = repository.list_feedback(db, page, page_size, status, verdict)
    return AdminFeedbackPage(items=[_item(r) for r in rows], page=page, page_size=page_size, total=total)


@router.patch(
    "/feedback/{feedback_id}", response_model=AdminFeedbackItem, dependencies=[Depends(csrf_checked_session)]
)
def update_feedback(
    feedback_id: uuid.UUID, body: FeedbackUpdate, db: Session = Depends(get_db)
) -> AdminFeedbackItem:
    row = db.get(Feedback, feedback_id)
    if row is None:
        raise ApiError(404, "feedback_not_found", "That feedback does not exist.")
    row.status = body.status
    db.commit()
    return _item(row)
