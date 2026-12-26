"""Plain data types shared by every engine step. No web or database code here."""

from dataclasses import dataclass, field
from enum import StrEnum


class RiskLevel(StrEnum):
    HIGH = "high"
    SUSPICIOUS = "suspicious"
    NO_STRONG_SIGNS = "no_strong_signs"
    NOT_ENOUGH_INFO = "not_enough_info"


class ScamType(StrEnum):
    UPI_PAYMENT = "upi_payment"
    BANK_KYC = "bank_kyc"
    AUTHORITY_THREAT = "authority_threat"
    COURIER = "courier"
    UTILITY_BILL = "utility_bill"
    FAMILY_EMERGENCY = "family_emergency"
    JOB_INTERNSHIP = "job_internship"
    TASK_EARNING = "task_earning"
    INVESTMENT = "investment"
    LOTTERY_PRIZE = "lottery_prize"
    LOAN_APP = "loan_app"
    PHISHING_LINK = "phishing_link"
    MALICIOUS_APP = "malicious_app"
    REFUND_SUPPORT = "refund_support"
    CALL_FORWARDING = "call_forwarding"
    OTHER = "other"


class Language(StrEnum):
    ENGLISH = "english"
    HINDI = "hindi"
    HINGLISH = "hinglish"
    UNKNOWN = "unknown"


class Severity(StrEnum):
    STRONG = "strong"
    MEDIUM = "medium"
    WEAK = "weak"


@dataclass(frozen=True)
class Bilingual:
    en: str
    hi: str

    def get(self, lang: str) -> str:
        return self.hi if lang == "hi" else self.en


@dataclass(frozen=True)
class Span:
    """A half-open range [start, end) counted in Unicode characters of the ORIGINAL text."""

    start: int
    end: int


@dataclass(frozen=True)
class NormalisedText:
    original: str
    text: str
    # offsets[i] is the position in `original` that produced text[i].
    offsets: tuple[int, ...]
    hidden_characters: int = 0

    def to_original(self, start: int, end: int) -> Span:
        if not self.offsets or start >= end:
            return Span(0, 0)
        return Span(self.offsets[start], self.offsets[end - 1] + 1)


@dataclass(frozen=True)
class FoundUrl:
    raw: str
    span: Span


@dataclass(frozen=True)
class UpiDetails:
    """What a upi:// link or a UPI ID claims. Nothing here is proof of who is paid."""

    raw: str
    payee_address: str | None
    payee_name: str | None
    amount: str | None
    currency: str | None
    note: str | None
    problems: tuple[str, ...] = ()
    is_payment_link: bool = True
    span: Span | None = None


@dataclass(frozen=True)
class Extracted:
    urls: tuple[FoundUrl, ...] = ()
    upi: tuple[UpiDetails, ...] = ()
    phones: tuple[str, ...] = ()
    amounts: tuple[str, ...] = ()


@dataclass(frozen=True)
class Signal:
    """One warning sign that was found. Only signals can change the score."""

    id: str
    group: str
    weight: int
    title: Bilingual
    explanation: Bilingual
    types: tuple[ScamType, ...] = ()
    span: Span | None = None
    # A supporting signal (for example urgency) is common in honest messages, so it
    # counts only when at least one non-supporting signal is present as well.
    supporting: bool = False
    # A floor is the lowest level allowed once this signal fires, whatever the model says.
    floor: RiskLevel | None = None

    @property
    def severity(self) -> Severity:
        # The model's opinion is a hint, however sure it is, so it is never shown as strong.
        if self.floor == RiskLevel.HIGH or (self.weight >= 30 and self.group != "model"):
            return Severity.STRONG
        return Severity.MEDIUM if self.weight >= 15 else Severity.WEAK


@dataclass(frozen=True)
class UrlReport:
    raw: str
    host: str
    registered_domain: str
    is_official: bool
    is_shortener: bool
    signals: tuple[Signal, ...] = ()


@dataclass(frozen=True)
class Verdict:
    level: RiskLevel
    scam_type: ScamType | None
    score: int
    signals: tuple[Signal, ...] = ()


@dataclass(frozen=True)
class AnalysisResult:
    level: RiskLevel
    scam_type: ScamType | None
    language: Language
    score: int
    signals: tuple[Signal, ...]
    urls: tuple[UrlReport, ...]
    upi: tuple[UpiDetails, ...]
    engine_version: str
    model_version: str | None
    model_probability: float | None = None
    phones: tuple[str, ...] = field(default=())
