"""Extra checks for the job page, where the user also fills in a few form fields."""

from dataclasses import dataclass

from app.engine.rule_catalog import TEXT_RULES, Rule
from app.engine.types import Signal

FREE_EMAIL_DOMAINS = frozenset(
    """gmail.com yahoo.com yahoo.in yahoo.co.in outlook.com hotmail.com rediffmail.com protonmail.com proton.me
    ymail.com live.com icloud.com aol.com mail.com zohomail.in""".split()
)
# Above this much a month for an offer that also skips the interview is not believable.
# It is a judgement, not a statistic, so it only counts next to another sign.
HIGH_MONTHLY_SALARY = 150_000

_RULES: dict[str, Rule] = {r.id: r for r in TEXT_RULES}


@dataclass(frozen=True)
class JobDetails:
    company: str | None = None
    email: str | None = None
    monthly_salary: int | None = None
    fee: int | None = None


def job_signals(details: JobDetails, found: list[Signal]) -> list[Signal]:
    """Signs that come from the form. Signs already found in the text are not repeated."""
    seen = {s.id for s in found}
    extra: list[Signal] = [_RULES["job_offer"].to_signal()] if "job_offer" not in seen else []
    if details.fee and "advance_fee" not in seen:
        extra.append(_RULES["advance_fee"].to_signal())
    domain = (details.email or "").rpartition("@")[2].lower()
    if domain in FREE_EMAIL_DOMAINS and details.company and "free_email_company" not in seen:
        extra.append(_RULES["free_email_company"].to_signal())
    too_good = details.monthly_salary is not None and details.monthly_salary >= HIGH_MONTHLY_SALARY
    if too_good and "no_interview_job" in seen and "unrealistic_income" not in seen:
        extra.append(_RULES["unrealistic_income"].to_signal())
    return extra
