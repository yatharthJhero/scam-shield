"""Step 5: judge a link from its TEXT ONLY.

Nothing here opens, expands or previews a link. Visiting it could tell the scammer that
the message was read, and would let strangers make our server request any address.
"""

import contextlib
import ipaddress
import re
from urllib.parse import unquote, urlsplit

from app.engine.brands import BRANDS, RESTRICTED_SUFFIXES, SHORTENERS, Brand
from app.engine.extract import split_domain
from app.engine.normalise import fold
from app.engine.rule_catalog import (
    URL_APK,
    URL_AT_TRICK,
    URL_BRAND_MISMATCH,
    URL_IP,
    URL_LOOKALIKE,
    URL_MANY_SUBDOMAINS,
    URL_PUNYCODE,
    URL_SENSITIVE_WORDS,
    URL_SHORTENER,
)
from app.engine.types import FoundUrl, Signal, UrlReport

_SENSITIVE = re.compile(
    r"log-?in|sign-?in|\bkyc|kyc\b|e-?kyc|verif|secure|update|unlock|suspend|reward|refund|claim|cashback|"
    r"lucky|prize|netbanking|\bpan-?card|re-?activat|support-?team|customer-?care"
)
# Short names such as "sbi" also occur inside ordinary words, so they must stand alone
# or be followed by a word scammers add.
_ADDED_WORDS = (
    r"(?:kyc|bank|yono|login|online|net|card|update|reward|rewards|secure|verify|care|help|support|india|pay|"
    r"offer|apk|app|service|account|rewardz|points?|delivery|parcel|express|track|careers?|jobs?|hr)*"
)
_DIGIT_SWAPS = str.maketrans("013457$", "oleasts")
_MIN_LOOKALIKE_LENGTH = 5


def _host_of(raw: str) -> tuple[str, str, bool]:
    """Return (host, rest of address, has user info). Never raises."""
    candidate = re.sub(r"^hxxp", "http", raw.strip(), flags=re.IGNORECASE)
    if "://" not in candidate:
        candidate = "http://" + candidate
    candidate = candidate.replace("\\", "/")  # browsers treat \ like /
    try:
        parts = urlsplit(candidate)
        host = (parts.hostname or "").rstrip(".").lower()
        rest = unquote(f"{parts.path}?{parts.query}").lower()
        return host, rest, "@" in parts.netloc
    except ValueError:
        return "", "", False


def _is_ip(host: str) -> bool:
    if host.isdigit() or re.fullmatch(r"0x[0-9a-f]+", host):
        return True  # http://3232235777 is a valid way to write an IP address
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def _registered_domain(host: str) -> str:
    parts = split_domain(host)
    if parts.domain and parts.suffix:
        return f"{parts.domain}.{parts.suffix}"
    return ".".join(host.split(".")[-2:])


def _belongs_to(host: str, domains: tuple[str, ...]) -> bool:
    return any(host == d or host.endswith("." + d) for d in domains)


def is_official(host: str) -> bool:
    if host.endswith(RESTRICTED_SUFFIXES):
        return True
    return any(_belongs_to(host, brand.domains) for brand in BRANDS)


def _mentions(token: str, brand: Brand) -> bool:
    for keyword in brand.keywords:
        if len(keyword) >= _MIN_LOOKALIKE_LENGTH and keyword in token:
            return True
        if re.fullmatch(rf"(?:my|e|the|get|go|in)?{keyword}{_ADDED_WORDS}\d*", token):
            return True
    return False


def _one_edit_apart(a: str, b: str) -> bool:
    """True if one letter was changed, added, removed or swapped with its neighbour."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diff = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
        if len(diff) == 1:
            return True
        return (
            len(diff) == 2
            and diff[1] == diff[0] + 1
            and a[diff[0]] == b[diff[1]]
            and a[diff[1]] == b[diff[0]]
        )
    longer, shorter = (a, b) if len(a) > len(b) else (b, a)
    return any(longer[:i] + longer[i + 1 :] == shorter for i in range(len(longer)))


def _imitates(token: str) -> bool:
    plain = token.translate(_DIGIT_SWAPS).replace("rn", "m").replace("vv", "w")
    for brand in BRANDS:
        for keyword in brand.keywords:
            if plain != token and (
                plain == keyword or (len(keyword) >= _MIN_LOOKALIKE_LENGTH and keyword in plain)
            ):
                return True
            if len(keyword) >= _MIN_LOOKALIKE_LENGTH + 1 and _one_edit_apart(token, keyword):
                return True
    return False


def check_url(found: FoundUrl) -> UrlReport:
    host, rest, has_userinfo = _host_of(found.raw)
    if not host:
        return UrlReport(found.raw, "", "", False, False)

    signals: list[Signal] = []
    registered = _registered_domain(host)
    official = is_official(host)
    shortener = registered in SHORTENERS or host in SHORTENERS

    if has_userinfo:
        signals.append(URL_AT_TRICK.to_signal(found.span))
    if _is_ip(host):
        signals.append(URL_IP.to_signal(found.span))
        registered = host
    elif not official and not shortener:
        signals.extend(_check_name(found, host, rest))
    if shortener:
        signals.append(URL_SHORTENER.to_signal(found.span))
    if re.search(r"\.apk\b", rest):
        signals.append(URL_APK.to_signal(found.span))
    return UrlReport(found.raw, host, registered, official, shortener, tuple(signals))


def _check_name(found: FoundUrl, host: str, rest: str) -> list[Signal]:
    signals: list[Signal] = []
    has_foreign_letters = not host.isascii() or "xn--" in host
    if has_foreign_letters:
        signals.append(URL_PUNYCODE.to_signal(found.span))
        with contextlib.suppress(UnicodeError):
            host = host.encode("ascii").decode("idna") if "xn--" in host else host

    folded = fold(host)
    tokens = [t for t in re.split(r"[.\-_]", folded) if t]
    # "https-sbi.co.in.example.com": a real name used only as decoration on the left.
    if any(_mentions(token, brand) for token in tokens for brand in BRANDS):
        rule = URL_LOOKALIKE if folded != host else URL_BRAND_MISMATCH
        signals.append(rule.to_signal(found.span))
    elif any(_imitates(token) for token in tokens):
        signals.append(URL_LOOKALIKE.to_signal(found.span))

    if host.count(".") >= 4:
        signals.append(URL_MANY_SUBDOMAINS.to_signal(found.span))
    if _SENSITIVE.search(f"{host} {rest}"):
        signals.append(URL_SENSITIVE_WORDS.to_signal(found.span))
    return signals
