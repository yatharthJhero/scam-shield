"""Step 4: match the text rules, taking negation and advice into account."""

import re
import unicodedata

from app.engine.rule_catalog import HIDDEN_CHARACTERS, TEXT_RULES, Rule
from app.engine.types import NormalisedText, Signal

_SENTENCE_END = re.compile(r"[!?\n।]|\.(?=\s|$)(?<!rs\.)(?<!no\.)(?<!a/c\.)")

# "nahi to" and "नहीं तो" mean "or else": they add a threat and do not negate anything.
# "never", "do not", ... but not "do not ignore/delay", which pushes the reader to act,
# and not "if you do not", which is a threat. "Could not be delivered" only
# describes a problem.
_NEGATOR_BEFORE = re.compile(
    r"(?<!if you )(?<!if u )\b(?:never|do not|don'?t|donot|does not|doesn'?t|will not|won'?t|not to|no need to|"
    r"should not|shouldn'?t|must not|nobody|no one|no|not|without|zero|avoid|refrain from|kabhi)\b"
    r"(?!\s+(?:ignore|delay|worry|miss|wait|panic|be late|hesitate|interview|exam|test|experience|doubt|problem|"
    r"later than|documents?|only|(?:be |been |yet )?(?:delivered|updated|verified|completed|linked)))"
    r"|कभी|नहीं(?! तो)|(?<![\u0900-\u097f])(?:मत|न)\s"
)
_NEGATOR_AFTER = re.compile(
    r"^[^.!?\n।]{0,22}?(?:\b(?:mat|na|nahi|nahin|not|never)\b(?! toh?\b)|मत|नहीं(?! तो)|(?<![\u0900-\u097f])न(?![\u0900-\u097f])|"
    r"\bwith (?:no ?one|nobody)\b)"
)
# Hindi and Hinglish put the "not" just before the verb: "OTP kisi ko mat batayein".
_NEGATOR_INSIDE = re.compile(
    r"\b(?:mat|na|nahi|nahin)\b(?! toh?\b)|(?<![\u0900-\u097f])(?:मत|न)\s|नहीं(?! तो)"
)
_LOOK_BACK = 90
# How far to look for the edges of a sentence. A limit keeps huge inputs fast.
_SENTENCE_REACH = 300


def _gap(limit: str) -> str:
    # Any character of the same sentence. A dot is allowed inside "499.00" and after "rs".
    return rf"(?:[^.!?\n।]|\.(?=[\da-z/])|(?<=rs)\.|(?<=no)\.){{0,{limit}}}?"


def compile_pattern(pattern: str) -> re.Pattern[str]:
    """Expand `~`, and simplify Hindi spelling the same way `normalise` does."""
    pattern = unicodedata.normalize("NFKC", pattern).replace("\u093c", "").replace("\u0901", "\u0902")
    pattern = re.sub(r"~\{(\d+)\}", lambda m: _gap(m.group(1)), pattern)
    pattern = pattern.replace("~", _gap("60"))
    # Python's \b does not treat Hindi vowel signs as letters, so end a Hindi word explicitly.
    pattern = re.sub(r"(?<=[\u0900-\u097f])\\b", r"(?![\\u0900-\\u097f])", pattern)
    return re.compile(pattern)


_COMPILED: tuple[
    tuple[Rule, tuple[re.Pattern[str], ...], re.Pattern[str] | None, re.Pattern[str] | None], ...
] = tuple(
    (
        rule,
        tuple(compile_pattern(p) for patterns in rule.patterns.values() for p in patterns),
        compile_pattern(rule.unless) if rule.unless else None,
        compile_pattern(rule.quiet_when) if rule.quiet_when else None,
    )
    for rule in TEXT_RULES
)


def _sentence_bounds(text: str, start: int, end: int) -> tuple[int, int]:
    left = max(0, start - _SENTENCE_REACH)
    right = min(len(text), end + _SENTENCE_REACH)
    for match in _SENTENCE_END.finditer(text, left, start):
        left = match.end()
    following = _SENTENCE_END.search(text, end, right)
    return left, following.start() if following else right


def is_negated(text: str, start: int, end: int) -> bool:
    """True when the matched words are being warned against rather than requested."""
    left, right = _sentence_bounds(text, start, end)
    before = text[max(left, start - _LOOK_BACK) : start]
    # "Do not worry, share your OTP": a comma plus a new instruction ends the negation,
    # but "never share PIN, CVV or OTP" is one list, so commas alone do not.
    if _NEGATOR_BEFORE.search(before):
        return True
    inside = text[start:end]
    if _NEGATOR_BEFORE.search(inside) or _NEGATOR_INSIDE.search(inside):
        return True
    return bool(_NEGATOR_AFTER.search(text[end:right]))


def find_text_signals(message: NormalisedText) -> list[Signal]:
    """Return at most one signal per rule: the first match that is a real request."""
    text = message.text
    signals: list[Signal] = []
    for rule, patterns, unless, quiet_when in _COMPILED:
        if quiet_when is not None and quiet_when.search(text):
            continue
        best: tuple[int, int] | None = None
        for pattern in patterns:
            for match in pattern.finditer(text):
                start, end = match.span()
                if start == end:
                    continue
                if unless is not None:
                    left, right = _sentence_bounds(text, start, end)
                    if unless.search(text, left, right):
                        continue
                if rule.respects_negation and is_negated(text, start, end):
                    continue
                if best is None or start < best[0]:
                    best = (start, end)
                break
        if best is not None:
            signals.append(rule.to_signal(message.to_original(*best)))

    if message.hidden_characters >= 2 and text.strip():
        signals.append(HIDDEN_CHARACTERS.to_signal())
    return signals
