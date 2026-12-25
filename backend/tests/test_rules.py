import pytest

from app.engine.pipeline import analyse
from app.engine.rule_catalog import ALL_RULES, TEXT_RULES
from tests.rule_cases import RULE_CASES

POSITIVE = [(rule, text) for rule, (yes, _) in RULE_CASES.items() for text in yes]
NEGATIVE = [(rule, text) for rule, (_, no) in RULE_CASES.items() for text in no]


def ids(text: str) -> set[str]:
    return {s.id for s in analyse(text).signals}


@pytest.mark.parametrize(("rule", "text"), POSITIVE)
def test_rule_fires(rule: str, text: str) -> None:
    assert rule in ids(text)


@pytest.mark.parametrize(("rule", "text"), NEGATIVE)
def test_rule_stays_quiet(rule: str, text: str) -> None:
    assert rule not in ids(text)


def test_every_rule_has_enough_examples() -> None:
    assert set(RULE_CASES) == {r.id for r in ALL_RULES}
    for rule, (yes, no) in RULE_CASES.items():
        assert len(yes) >= 2 and len(no) >= 2, rule


def test_rule_ids_are_unique_and_text_is_bilingual() -> None:
    assert len({r.id for r in ALL_RULES}) == len(ALL_RULES)
    for rule in ALL_RULES:
        for text in (rule.title, rule.explanation):
            assert text.en and any("\u0900" <= c <= "\u097f" for c in text.hi), rule.id


def test_every_text_rule_covers_three_languages() -> None:
    for rule in TEXT_RULES:
        assert set(rule.languages) == {"english", "hindi", "hinglish"}, rule.id
