"""The data steps that protect the results from leaking or lying."""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from prepare import assign_splits, clean, row, similar_pairs, without_exact_copies

PARCEL = "Your parcel number {} is held at the depot, pay the redelivery fee at https://link.example/{} today"


def make(text: str, kind: str = "scam", origin: str = "real", pinned: str = "") -> dict[str, object]:
    return row(text, kind, "test", origin, pinned=pinned)


def test_cleaning_hides_personal_details_and_dataset_tags() -> None:
    assert clean("Call +91 98123 45678 or a.b@corp.com <URL> <NAMED_ENTITY>") == (
        "Call 9000000000 or name@mail.example https://link.example/x"
    )


def test_copies_that_differ_only_in_numbers_are_removed() -> None:
    kept, dropped = without_exact_copies([make(PARCEL.format(1, "a")), make(PARCEL.format(2, "b"))])
    assert len(kept) == 1 and dropped["exact copies"] == 1


def test_copies_with_opposite_labels_are_not_trusted() -> None:
    kept, _ = without_exact_copies([make(PARCEL.format(1, "a")), make(PARCEL.format(2, "b"), kind="genuine")])
    assert kept == []


def test_similar_messages_never_cross_the_split() -> None:
    texts = [
        f"{PARCEL.format(1, 'a')} {ending}"
        for ending in ("please", "thanks a lot", "before noon", "or lose it")
    ]
    others = [
        make(f"Completely different note about {w} for the {w} club meeting")
        for w in ("chess", "rowing", "violin")
    ]
    rows, dropped = without_exact_copies([make(t) for t in texts] + others)
    kept = assign_splits(rows, similar_pairs(rows, least=0.5), dropped)
    assert len({r["split"] for r in kept if "parcel" in r["text"]}) == 1


def test_synthetic_text_close_to_a_test_message_is_dropped() -> None:
    clubs = [
        make(f"Notes about {w} for the {w} club meeting", pinned="test")
        for w in ("chess", "rowing", "violin")
    ]
    real = [
        make(PARCEL.format(1, "a") + ending, pinned="test")
        for ending in ("", " or it will go back to the sender")
    ]
    made_up = [
        make(PARCEL.format(1, "a") + " please", origin="synthetic", pinned="train"),
        make("Grandmother is baking bread this evening", origin="synthetic", pinned="train"),
    ]
    rows, _ = without_exact_copies([*clubs, *real, *made_up])
    kept = assign_splits(rows, similar_pairs(rows), Counter())
    assert [r["text"][:11] for r in kept if r["origin"] == "synthetic"] == ["Grandmother"]
