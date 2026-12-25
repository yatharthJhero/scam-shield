"""Read upi:// payment links (the content of most Indian payment QR codes).

A link that parses correctly only tells us what it CLAIMS. The payee name is free text
typed by whoever made the code, so it is never treated as proof of identity.
"""

import re
from urllib.parse import parse_qsl

from app.engine.rule_catalog import UPI_LURE_NOTE, UPI_MALFORMED
from app.engine.types import Signal, Span, UpiDetails

UPI_ID = re.compile(r"(?<![a-z0-9._-])[a-z0-9][a-z0-9._-]{1,100}@[a-z][a-z0-9]{1,63}", re.IGNORECASE)
_AMOUNT = re.compile(r"\d{1,9}(\.\d{1,2})?")
_LURE = re.compile(
    r"refund|cash\s?back|prize|lottery|reward|winner|receive|credit to you|claim|kyc|verif|"
    r"रिफंड|कैशबैक|इनाम|लॉटरी|वापस",
    re.IGNORECASE,
)
_FIELDS = ("pa", "pn", "am", "cu", "tn")


def is_upi_link(text: str) -> bool:
    return text.strip().lower().startswith("upi:")


def parse_upi_link(raw: str, span: Span | None = None) -> UpiDetails:
    query = raw.strip().partition("?")[2]
    values: dict[str, str] = {}
    problems: list[str] = []
    try:
        pairs = parse_qsl(query, keep_blank_values=True, max_num_fields=50)
    except ValueError:
        pairs = []
        problems.append("unreadable")

    for key, value in pairs:
        key = key.strip().lower()
        if key not in _FIELDS:
            continue
        if key in values:
            # Apps may disagree on which copy to use, so a repeat is worth a warning.
            if f"repeated_{key}" not in problems:
                problems.append(f"repeated_{key}")
            continue
        values[key] = value.strip()[:200]

    address = values.get("pa") or None
    if address is None:
        problems.append("missing_pa")
    elif not UPI_ID.fullmatch(address):
        problems.append("invalid_pa")

    amount = values.get("am") or None
    if amount is not None and not _AMOUNT.fullmatch(amount):
        problems.append("invalid_am")
    currency = (values.get("cu") or "").upper() or None
    if currency not in (None, "INR"):
        problems.append("unusual_cu")

    return UpiDetails(
        raw=raw.strip(),
        payee_address=address,
        payee_name=values.get("pn") or None,
        amount=amount,
        currency=currency,
        note=values.get("tn") or None,
        problems=tuple(problems),
        span=span,
    )


def check_upi(details: UpiDetails) -> list[Signal]:
    if not details.is_payment_link:
        return []
    signals: list[Signal] = []
    if _LURE.search(f"{details.note or ''} {details.payee_name or ''}"):
        signals.append(UPI_LURE_NOTE.to_signal(details.span))
    # A missing amount is normal (shop stickers), but these problems are not.
    if details.problems:
        signals.append(UPI_MALFORMED.to_signal(details.span))
    return signals
