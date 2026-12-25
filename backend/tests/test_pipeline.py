import time

import pytest

from app.engine.combine import GROUP_CAPS
from app.engine.pipeline import MAX_TEXT_LENGTH, analyse
from app.engine.rule_catalog import ALL_RULES
from app.engine.types import Language, RiskLevel
from tests.expected_cases import EXPECTED

GENUINE = [
    "Dear Customer, OTP for transaction of INR 1,250.00 at AMAZON is 482913. Valid for 10 mins. Do not share OTP with anyone.",
    "Your a/c XX4821 is credited with Rs 25,000.00 on 01-12-26 by NEFT. Avl bal Rs 41,230.55",
    "Your electricity bill of Rs 1,240 is due on 15 Jan. Pay on the official app or at the counter.",
    "Out for delivery: your order will reach you today by 9 PM. Share OTP 4431 with the delivery agent.",
    "Never share your OTP, UPI PIN or CVV with anyone. The bank never asks for these details.",
    "EMI of Rs 4,200 for your loan is due on 05-Jan. Please maintain sufficient balance.",
    "Your KYC has been updated successfully. Thank you for banking with us.",
    "आपके खाते में 5000 रुपये जमा हुए हैं। शेष राशि 12,340 रुपये है।",
    "अपना ओटीपी, पिन या पासवर्ड किसी को न बताएं।",
    "Bijli ka bill 1240 rupaye hai, 15 tarikh tak bhar dena",
    "Maa main ghar pahunch gaya, khana kha liya",
    "We are pleased to invite you to an interview for the Software Engineer role. We do not charge candidates any fee.",
    "Kal class 10 baje hai, notes le aana",
    "Hi, can you review my pull request today? It is a bit urgent.",
]


@pytest.mark.parametrize(("text", "levels", "scam_type"), EXPECTED)
def test_promised_behaviour(text: str, levels: set[str], scam_type: str | None) -> None:
    result = analyse(text)
    assert result.level in levels
    assert result.scam_type == scam_type


@pytest.mark.parametrize("text", GENUINE)
def test_genuine_messages_raise_no_alarm(text: str) -> None:
    result = analyse(text)
    assert result.level is RiskLevel.NO_STRONG_SIGNS, [s.id for s in result.signals]


@pytest.mark.parametrize("text", ["", "   \n ", "😀😀🎉", "ok", "\u200b\u200b", "?!...", "12345"])
def test_too_little_text(text: str) -> None:
    result = analyse(text)
    assert result.level is RiskLevel.NOT_ENOUGH_INFO
    assert result.signals == ()


def test_no_single_ordinary_sign_can_reach_high() -> None:
    """Only rules with an explicit HIGH floor may decide alone."""
    for rule in ALL_RULES:
        if rule.floor is not RiskLevel.HIGH:
            assert min(rule.weight, GROUP_CAPS[rule.group]) < 55, rule.id


def test_repeating_words_does_not_inflate_the_score() -> None:
    once = analyse("Your account will be blocked. Act now.")
    many = analyse("Your account will be blocked. Act now. " * 20)
    assert once.score == many.score


@pytest.mark.parametrize(
    "text",
    [
        "😀 नमस्ते! Your KYC has expired 😡 share your OTP",
        "Ｓｈａｒｅ your O\u200bT\u200bP",
        "ﬁrst: share your OTP",
        "Line one\r\n\r\n  share   your\tOTP please",
    ],
)
def test_highlights_point_to_the_original_text(text: str) -> None:
    signal = next(s for s in analyse(text).signals if s.id == "ask_secret")
    assert signal.span is not None
    highlighted = text[signal.span.start : signal.span.end]
    assert highlighted[0] in "sSＳ" and highlighted[-1] == "P"


def test_lookalike_letters_do_not_hide_a_request() -> None:
    assert analyse("Ѕhаrе yоur ОТР now please").level is RiskLevel.HIGH  # Cyrillic letters


def test_very_long_input_is_fast() -> None:
    texts = ["a" * 10_000, "share " * 1_600, "your account " * 750, "1 " * 5_000, "a." * 5_000, "rs. " * 2_500,
             "pay registration " * 600, "scan qr pin to " * 660, "a-" * 5_000, "http://" * 1_400]  # fmt: skip
    for text in texts:
        started = time.perf_counter()
        analyse(text[:MAX_TEXT_LENGTH])
        assert time.perf_counter() - started < 1.5, text[:20]


def test_markup_is_treated_as_plain_text() -> None:
    result = analyse("<script>alert('x')</script> <img src=x onerror=alert(1)> Your account will be blocked")
    assert "account_block_threat" in {s.id for s in result.signals}


@pytest.mark.parametrize(
    ("text", "language"),
    [
        ("Your parcel has been delivered to the front desk", Language.ENGLISH),
        ("Aapka khata band ho jayega, turant call karein", Language.HINGLISH),
        ("आपका खाता बंद हो जाएगा", Language.HINDI),
        ("123 456", Language.UNKNOWN),
        ("Съешь ещё этих мягких французских булок", Language.UNKNOWN),
    ],
)
def test_language(text: str, language: Language) -> None:
    assert analyse(text).language is language
