"""Remove personal details from a message the user agreed to share.

It prefers removing too much. It cannot find every name or address, which is why the
website shows the user the text first and why an admin reviews what is stored.
"""

import re

from app.engine.normalise import normalise

_LINK = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
_UPI_LINK = re.compile(r"upi:[^\s<>\"']+", re.IGNORECASE)
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", re.UNICODE)
_UPI_ID = re.compile(r"[\w.-]{2,}@[a-z][\w]+", re.IGNORECASE)
_PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.IGNORECASE)
_IFSC = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b", re.IGNORECASE)
_PHONE = re.compile(r"(?<!\d)(?:\+?91[\s.-]*|0)?[6-9](?:[\s.-]*\d){9}(?!\d)")
_MASKED_ACCOUNT = re.compile(r"\b[xX*]{2,}[\s-]*\d{2,}")
_AMOUNT = r"(?:rs\.?|inr|₹)\s?"
# Runs of 4+ digits, also when split by spaces or dashes (card and Aadhaar numbers).
_LONG_NUMBER = re.compile(r"(?<![\d,])\d(?:[ -]?\d){3,}(?!\d)")
_GREETING = re.compile(
    r"\b(dear|hi|hello|hey|mr\.?|mrs\.?|ms\.?|shri|smt\.?|priya|प्रिय|श्री|श्रीमती)\s+"
    r"(?!customer|user|sir|madam|consumer|candidate|student|friend|ग्राहक|उपभोक्ता)([^\W\d_][\w.]*(?:\s+[A-Z][\w.]*)?)",
    re.IGNORECASE,
)


def _shorten_link(match: re.Match[str]) -> str:
    # Keep the website name, which is useful evidence. Paths can hold personal tokens.
    host = re.sub(r"^https?://", "", match.group(), flags=re.IGNORECASE)
    host = re.split(r"[/?#]", host, maxsplit=1)[0].rpartition("@")[2]
    return f"[link {host}]"


def _mask_number(match: re.Match[str]) -> str:
    text, start = match.string, match.start()
    is_amount = re.search(rf"{_AMOUNT}$", text[max(0, start - 6) : start], re.IGNORECASE)
    if is_amount and len(re.sub(r"\D", "", match.group())) <= 7:
        return match.group()
    return "[number]"


def redact(text: str) -> str:
    # Hindi digits and full-width digits become 0-9, and hidden characters disappear,
    # so that "९८७६५ ४३२१०" is caught as a phone number too.
    message = normalise(text)
    plain = "".join(
        folded if folded.isdigit() else message.original[offset]
        for folded, offset in zip(message.text, message.offsets, strict=True)
    )
    plain = _UPI_LINK.sub("[upi link]", plain)
    links: list[str] = []

    def keep_link(match: re.Match[str]) -> str:
        links.append(_shorten_link(match))
        return f"\x00{len(links) - 1}\x00"  # protect it from the number rule below

    plain = _LINK.sub(keep_link, plain)
    plain = _EMAIL.sub("[email]", plain)
    plain = _UPI_ID.sub("[upi id]", plain)
    plain = _PAN.sub("[pan]", plain)
    plain = _IFSC.sub("[ifsc]", plain)
    plain = _PHONE.sub("[phone]", plain)
    plain = _MASKED_ACCOUNT.sub("[account]", plain)
    plain = _LONG_NUMBER.sub(_mask_number, plain)
    plain = _GREETING.sub(r"\1 [name]", plain)
    return re.sub(r"\x00(\d+)\x00", lambda m: links[int(m.group(1))], plain).strip()
