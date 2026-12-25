"""Step 3: pull out links, UPI IDs, phone numbers and amounts."""

import re

import tldextract

from app.engine.types import Extracted, FoundUrl, NormalisedText, Span, UpiDetails
from app.engine.upi import UPI_ID, parse_upi_link

MAX_URLS = 10

# suffix_list_urls=() makes tldextract use its bundled public suffix list, so analysing
# a message never causes a network request.
split_domain = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True)

_UPI_LINK = re.compile(r"upi:(?://)?[^\s<>\"']+", re.IGNORECASE)
_URL_WITH_SCHEME = re.compile(r"(?:https?|hxxps?)://[^\s<>\"'\u0900-\u097f]+", re.IGNORECASE)
_BARE_DOMAIN = re.compile(
    r"(?<![\w@.-])(?:[a-z0-9](?:[a-z0-9-]{0,62})\.){1,6}[a-z]{2,24}(?::\d{2,5})?(?:/[^\s<>\"']*)?(?![\w@])",
    re.IGNORECASE,
)
_PHONE = re.compile(
    r"(?<![\w.])(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\w)|(?<![\w.])1[68]00[\s-]?\d{2,4}[\s-]?\d{3,5}(?!\w)"
)
_AMOUNT = re.compile(
    r"(?:rs\.?|inr|₹)\s?\d[\d,]*(?:\.\d{1,2})?(?:\s?(?:lakhs?|crores?|k)\b)?"
    r"|\d[\d,]*(?:\.\d{1,2})?\s?(?:rs\b|rupees|rupaye|rupay|lakhs?\b|crores?\b|रुपये|रुपए|लाख|करोड)",
    re.IGNORECASE,
)
_TRAILING = ".,;:!?)]}'\"।"


def _overlaps(start: int, end: int, taken: list[tuple[int, int]]) -> bool:
    return any(start < b and end > a for a, b in taken)


def _is_real_bare_domain(candidate: str) -> bool:
    """Reject things like "today.Please" or "file.pdf" that only look like a domain."""
    host = re.split(r"[/:]", candidate, maxsplit=1)[0]
    parts = split_domain(host)
    if not parts.suffix or not parts.domain:
        return False
    # "blocked.Call now" and "done.In case": a sentence with no space after the full stop.
    last = host.rsplit(".", 1)[1]
    if last[0].isupper() and last[1:].islower() and not host[0].isupper():
        return False
    looks_deliberate = (
        "/" in candidate or "-" in host or host.lower().startswith("www.") or any(c.isdigit() for c in host)
    )
    common = parts.suffix.lower() in {
        "com",
        "in",
        "co.in",
        "org",
        "net",
        "info",
        "online",
        "site",
        "xyz",
        "top",
        "app",
        "io",
        "shop",
        "club",
        "live",
        "ly",
        "me",
        "co",
        "link",
        "click",
        "bank.in",
        "gov.in",
        "org.in",
        "vip",
        "store",
    }
    return looks_deliberate or common


def extract(message: NormalisedText) -> Extracted:
    # Links are read from the ORIGINAL text: look-alike letters in a link are evidence.
    text = message.original
    from_norm = message.to_original
    taken: list[tuple[int, int]] = []
    urls: list[FoundUrl] = []
    upi: list[UpiDetails] = []

    for match in _UPI_LINK.finditer(text):
        raw = match.group().rstrip(_TRAILING)
        span = Span(match.start(), match.start() + len(raw))
        taken.append((span.start, span.end))
        upi.append(parse_upi_link(raw, span))

    for pattern in (_URL_WITH_SCHEME, _BARE_DOMAIN):
        for match in pattern.finditer(text):
            raw = match.group().rstrip(_TRAILING)
            start, end = match.start(), match.start() + len(raw)
            if _overlaps(start, end, taken):
                continue
            if pattern is _BARE_DOMAIN and not _is_real_bare_domain(raw):
                continue
            taken.append((start, end))
            urls.append(FoundUrl(raw, Span(start, end)))

    for match in UPI_ID.finditer(text):
        followed_by_domain = (
            text[match.end() : match.end() + 1] == "." and text[match.end() + 1 : match.end() + 2].isalpha()
        )
        if followed_by_domain or _overlaps(match.start(), match.end(), taken):
            continue  # name@gmail.com is an email address, not a UPI ID
        span = Span(match.start(), match.end())
        upi.append(UpiDetails(match.group(), match.group(), None, None, None, None, (), False, span))

    normal = message.text
    phones = tuple(dict.fromkeys(m.group().strip() for m in _PHONE.finditer(normal)))
    amounts = tuple(
        dict.fromkeys(
            text[from_norm(m.start(), m.end()).start : from_norm(m.start(), m.end()).end].strip()
            for m in _AMOUNT.finditer(normal)
        )
    )
    urls.sort(key=lambda u: u.span.start)
    return Extracted(tuple(urls[:MAX_URLS]), tuple(upi[:MAX_URLS]), phones[:20], amounts[:20])
