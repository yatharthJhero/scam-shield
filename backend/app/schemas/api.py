"""Request and response shapes. These also produce the OpenAPI documentation at /docs."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.engine.pipeline import MAX_TEXT_LENGTH
from app.engine.types import Language, RiskLevel, ScamType, Severity

Lang = Literal["en", "hi"]
MessageText = Annotated[str, StringConstraints(max_length=MAX_TEXT_LENGTH)]
ShortText = Annotated[str, StringConstraints(max_length=200, strip_whitespace=True)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AnalyzeRequest(Strict):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "text": "Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login",
                    "input_type": "message",
                    "language": "en",
                }
            ]
        },
    )
    text: MessageText = Field(description="The message, link or decoded QR content.")
    input_type: Literal["message", "link", "qr", "screenshot"] = "message"
    language: Lang = Field("en", description="Language of the explanation, not of the message.")


class JobRequest(Strict):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "text": "Congratulations! You are selected without interview. Pay the registration fee to join.",
                    "company": "Example Tech",
                    "email": "example.hr@gmail.com",
                    "monthly_salary": 45000,
                    "fee": 1499,
                    "language": "en",
                }
            ]
        },
    )
    text: MessageText
    company: ShortText | None = None
    email: ShortText | None = None
    monthly_salary: int | None = Field(None, ge=0, le=100_000_000, description="Rupees per month.")
    fee: int | None = Field(
        None, ge=0, le=100_000_000, description="Any amount you were asked to pay, in rupees."
    )
    language: Lang = "en"


class Reason(BaseModel):
    id: str
    title: str
    explanation: str
    severity: Severity
    start: int | None = Field(
        None, description="First character of the highlight, counted in Unicode characters."
    )
    end: int | None = Field(None, description="One past the last character. Null when no exact words apply.")


class UrlInfo(BaseModel):
    url: str
    host: str
    registered_domain: str = Field(description="The part that shows who owns the website.")
    known_site: bool = Field(
        description="On our list of official domains. This does not prove the message is honest."
    )
    destination_hidden: bool


class UpiInfo(BaseModel):
    kind: Literal["payment_link", "upi_id"]
    payee_address: str | None
    payee_name: str | None
    amount: str | None
    currency: str | None
    note: str | None
    problems: list[str]


class ExtractedInfo(BaseModel):
    urls: list[UrlInfo]
    upi: list[UpiInfo]


class AnalysisResponse(BaseModel):
    analysis_id: uuid.UUID
    risk_level: RiskLevel
    scam_type: ScamType | None
    summary: str
    reasons: list[Reason]
    extracted: ExtractedInfo
    next_steps: list[str]
    limitations: str
    message_language: Language
    engine_version: str
    model_version: str | None


class FeedbackRequest(Strict):
    analysis_id: uuid.UUID
    verdict: Literal["correct", "incorrect"]
    consent: bool = Field(False, description="True only if the user agreed to share the message.")
    message: MessageText | None = Field(None, description="Personal details are removed before it is stored.")

    @model_validator(mode="after")
    def message_needs_consent(self) -> "FeedbackRequest":
        if self.message and not self.consent:
            raise ValueError("a message can be sent only with consent")
        return self


class FeedbackResponse(BaseModel):
    id: uuid.UUID
    stored_text: str | None = Field(description="Exactly what was stored after removing personal details.")


class DailyCount(BaseModel):
    date: str
    total: int
    warned: int


class StatsResponse(BaseModel):
    total_checks: int
    by_risk_level: dict[str, int]
    by_scam_type: dict[str, int]
    by_language: dict[str, int]
    feedback: dict[str, int]
    daily: list[DailyCount]


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    database: Literal["ok", "unavailable"]
    engine_version: str
    model_version: str | None


class LoginRequest(Strict):
    username: ShortText
    password: Annotated[str, StringConstraints(min_length=1, max_length=200)]


class AdminInfo(BaseModel):
    username: str


ReviewStatus = Literal["new", "reviewed", "dismissed"]


class AdminFeedbackItem(BaseModel):
    id: uuid.UUID
    analysis_id: uuid.UUID
    verdict: str
    redacted_text: str | None
    status: str
    created_at: datetime
    risk_level: str
    scam_type: str | None
    rule_ids: list[str]


class AdminFeedbackPage(BaseModel):
    items: list[AdminFeedbackItem]
    page: int
    page_size: int
    total: int


class FeedbackUpdate(Strict):
    status: ReviewStatus


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
