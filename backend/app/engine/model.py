"""Step 6: the trained text model (TF-IDF + logistic regression), run without scikit-learn.

Training happens in ml/src/train.py, which imports `word_features` and `char_features` from
this file. Training and the live API therefore see exactly the same input. The trained model
is a plain JSON file of numbers: unlike a pickle, loading it can never run code.
"""

import gzip
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

from app.engine.combine import SUSPICIOUS_THRESHOLD
from app.engine.extract import extract
from app.engine.types import Bilingual, NormalisedText, Signal

MODEL_FILE = Path(__file__).with_name("model.json.gz")
MIN_WORDS = 4  # with fewer words the model is only guessing

_TOKEN = re.compile(
    r"(?P<rs>₹|\brs\b\.?|\binr\b)|(?P<num>\d[\d,.:/-]*)|(?P<word>[a-z\u0900-\u0963\u0970-\u097f]+)"
)
_PLACEHOLDERS = {"rs": "<rs>", "num": "<num>"}


@dataclass(frozen=True)
class Token:
    value: str
    start: int
    end: int

    @property
    def is_word(self) -> bool:
        return not self.value.startswith("<")


def tokenise(message: NormalisedText) -> list[Token]:
    """Split into words. Links and numbers become markers, so the model cannot memorise them."""
    text = message.text
    tokens: list[Token] = []
    links = [(found.raw, "<link>") for found in extract(message).urls]
    spots: list[tuple[int, int, str]] = []
    cursor = 0
    for raw, marker in links:
        start = text.find(raw.lower(), cursor)
        if start >= 0:
            cursor = start + len(raw)
            spots.append((start, cursor, marker))
    position = 0
    for start, end, marker in [*spots, (len(text), len(text), "")]:
        for match in _TOKEN.finditer(text, position, start):
            kind = match.lastgroup or "word"
            tokens.append(Token(_PLACEHOLDERS.get(kind, match.group()), match.start(), match.end()))
        if marker:
            tokens.append(Token(marker, start, end))
        position = end
    return tokens


def word_features(values: list[str]) -> list[str]:
    """Single words and pairs of neighbours: "otp", "share otp"."""
    return values + [f"{a} {b}" for a, b in pairwise(values)]


def char_features(values: list[str]) -> list[str]:
    """Pieces of 3 to 5 letters inside each word. They survive spelling mistakes and Hinglish variants."""
    return [piece for value in values if not value.startswith("<") for piece in _pieces(value)]


@lru_cache(maxsize=20_000)
def _pieces(word: str) -> tuple[str, ...]:
    padded = f"_{word}_"
    return tuple(padded[i : i + n] for n in (3, 4, 5) for i in range(len(padded) - n + 1))


@dataclass(frozen=True)
class Block:
    """One TF-IDF block: feature -> (idf, coefficient)."""

    weights: dict[str, tuple[float, float]]

    def contributions(self, features: list[str]) -> dict[str, float]:
        """How far each feature pushes the answer. The sum is this block's part of the score."""
        values = {
            f: ((1 + math.log(count)) * self.weights[f][0], self.weights[f][1])
            for f, count in Counter(features).items()
            if f in self.weights
        }
        length = math.sqrt(sum(v * v for v, _ in values.values()))
        return {f: v / length * coefficient for f, (v, coefficient) in values.items()} if length else {}


@dataclass(frozen=True)
class TextModel:
    version: str
    intercept: float
    words: Block
    chars: Block
    start: float  # the model adds nothing below this probability
    max_points: int  # and at most this much at probability 1

    def probability(self, values: list[str]) -> float:
        total = self.intercept
        total += sum(self.words.contributions(word_features(values)).values())
        total += sum(self.chars.contributions(char_features(values)).values())
        return 1 / (1 + math.exp(-total))

    def points(self, probability: float) -> int:
        if probability <= self.start:
            return 0
        return round(self.max_points * (probability - self.start) / (1 - self.start))

    def strongest_words(self, tokens: list[Token], width: int = 6) -> tuple[int, int] | None:
        """The run of up to `width` words that pushed most towards "scam"."""
        values = [t.value for t in tokens]
        by_word = self.words.contributions(word_features(values))
        by_piece = self.chars.contributions(char_features(values))
        counts: dict[str, int] = defaultdict(int)
        for value in values:
            counts[value] += 1
        piece_counts = Counter(char_features(values))
        push = [
            by_word.get(v, 0) / counts[v]
            + (sum(by_piece.get(p, 0) / piece_counts[p] for p in _pieces(v)) if not v.startswith("<") else 0)
            for v in values
        ]
        best, best_sum = None, 0.0
        for i in range(len(tokens)):
            for j in range(i + 1, min(i + width, len(tokens)) + 1):
                if (total := sum(push[i:j])) > best_sum:
                    best, best_sum = (tokens[i].start, tokens[j - 1].end), total
        return best


@lru_cache(maxsize=1)
def load_model() -> TextModel | None:
    """None when no model file exists: the rules then work alone."""
    if not MODEL_FILE.exists():
        return None
    with gzip.open(MODEL_FILE, "rt", encoding="utf-8") as file:
        data = json.load(file)
    words, chars = (Block({f: (idf, c) for f, idf, c in data[name]}) for name in ("words", "chars"))
    return TextModel(data["version"], data["intercept"], words, chars, data["start"], data["max_points"])


TITLE = Bilingual("Worded like known scam messages", "जाने-पहचाने ठगी वाले संदेशों जैसी भाषा")
EXPLANATION = Bilingual(
    "Our trained model compared the wording with thousands of reported scams and genuine messages. "
    "It can be wrong, so treat it as a hint, not proof.",
    "हमारे प्रशिक्षित मॉडल ने इसकी भाषा की तुलना ठगी के हज़ारों दर्ज संदेशों और असली संदेशों से की। "
    "यह गलत भी हो सकता है, इसलिए इसे इशारा समझें, सबूत नहीं।",
)


def only_supports(points: int, wants_response: bool) -> bool:
    """Must the model's opinion lean on a rule, or may it warn by itself?

    A bank receipt can sound like a scam that copies bank receipts, so a message that asks for
    no response is never flagged by the model alone. A half-confident opinion is not enough
    either: otherwise it would turn harmless urgency ("call me urgently") into a warning.
    """
    return not wants_response or points < SUSPICIOUS_THRESHOLD


def model_signal(
    message: NormalisedText, model: TextModel, wants_response: bool
) -> tuple[float | None, Signal | None]:
    """The model's opinion as one more signal, scored and shown like any rule."""
    tokens = tokenise(message)
    if sum(t.is_word for t in tokens) < MIN_WORDS:
        return None, None
    probability = model.probability([t.value for t in tokens])
    points = model.points(probability)
    if points == 0:
        return probability, None
    span = model.strongest_words(tokens)
    return probability, Signal(
        id="wording_model",
        group="model",
        weight=points,
        title=TITLE,
        explanation=EXPLANATION,
        span=message.to_original(*span) if span else None,
        supporting=only_supports(points, wants_response),
    )
