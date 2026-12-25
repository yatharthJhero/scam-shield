"""The trained model as one careful voice among the rules."""

import pytest

from app.engine.combine import GROUP_CAPS, HIGH_THRESHOLD, combine
from app.engine.model import char_features, load_model, model_signal, only_supports, tokenise, word_features
from app.engine.normalise import normalise
from app.engine.pipeline import analyse, model_version
from app.engine.types import RiskLevel

SCAM = "We were unable to deliver your parcel, a small fee is unpaid. Reschedule here: https://post-office.example/pay"


def values(text: str) -> list[str]:
    return [t.value for t in tokenise(normalise(text))]


def test_links_and_numbers_become_markers() -> None:
    assert values("Pay ₹499 at https://a.example/x?id=7 today") == [
        "pay",
        "<rs>",
        "<num>",
        "at",
        "<link>",
        "today",
    ]
    assert values("रु नहीं, 500 रुपये भेजें") == ["रु", "नहीं", "<num>", "रुपये", "भेजें"]


def test_features_are_words_pairs_and_letter_pieces() -> None:
    assert word_features(["share", "otp"]) == ["share", "otp", "share otp"]
    assert char_features(["otp", "<num>"]) == ["_ot", "otp", "tp_", "_otp", "otp_", "_otp_"]


def test_token_positions_point_at_the_message() -> None:
    message = normalise("Your OTP is 4821")
    assert [message.text[t.start : t.end] for t in tokenise(message)] == ["your", "otp", "is", "4821"]


def test_model_is_loaded_and_its_version_is_reported() -> None:
    assert load_model() is not None
    assert analyse("hello there my friend").model_version == model_version() is not None


def test_a_scam_without_known_phrases_is_caught_and_highlighted() -> None:
    result = analyse(SCAM)
    assert result.level is not RiskLevel.NO_STRONG_SIGNS
    signal = next(s for s in result.signals if s.id == "wording_model")
    assert signal.span is not None and SCAM[signal.span.start : signal.span.end].strip()


def test_model_does_not_cut_a_rule_highlight_in_two() -> None:
    result = analyse(
        "Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login"
    )
    spans = [(s.id, s.span) for s in result.signals if s.span]
    ours = next((span for name, span in spans if name == "wording_model"), None)
    assert ours is None or all(
        s.end <= ours.start or ours.end <= s.start for name, s in spans if name != "wording_model"
    )


def test_model_alone_can_never_say_high_risk() -> None:
    model = load_model()
    assert model is not None
    assert model.points(1.0) <= GROUP_CAPS["model"] < HIGH_THRESHOLD
    _, signal = model_signal(normalise(SCAM), model, wants_response=True)
    assert signal is not None
    assert combine([signal]).level is not RiskLevel.HIGH


def test_the_model_is_never_shown_as_a_strong_sign() -> None:
    text = "Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login"
    opinion = next(s for s in analyse(text).signals if s.id == "wording_model")
    assert opinion.weight == 40 and opinion.severity == "medium"


@pytest.mark.parametrize(
    ("points", "wants_response", "expected"), [(40, True, False), (40, False, True), (10, True, True)]
)
def test_when_the_model_needs_a_rule_to_agree(points: int, wants_response: bool, expected: bool) -> None:
    assert only_supports(points, wants_response) is expected


def test_short_text_gets_no_opinion() -> None:
    model = load_model()
    assert model is not None
    assert model_signal(normalise("claim prize now"), model, True) == (None, None)


def test_rules_work_when_there_is_no_model_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("app.engine.pipeline.load_model", lambda: None)
    result = analyse("Share your OTP with me now to stop the block")
    assert result.level is RiskLevel.HIGH
    assert result.model_version is None
