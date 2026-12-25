"""Step 2: clean, relabel, remove duplicates, and split without leaking similar messages.

Labels: 1 = scam, 0 = genuine. Unwanted advertising ("spam") is neither: it is kept out of
training and out of the headline results, and reported on its own line. See docs/DATA.md.
"""

import csv
import hashlib
import html
import json
import re
import tarfile
from collections import Counter, defaultdict
from collections.abc import Iterator
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from common import DATA, DATASET, PROCESSED, RAW, SEED, write_json
from app.engine.combine import combine
from app.engine.extract import extract
from app.engine.language import detect_language
from app.engine.model import tokenise
from app.engine.normalise import normalise
from app.engine.pipeline import find_rule_signals

csv.field_size_limit(10**8)
Row = dict[str, Any]

# The public sets hide links and numbers behind tags such as <URL>. Neutral stand-ins make the
# text look like what a user would paste, and stop the model from learning the tags themselves.
STAND_INS = {
    "URL": "https://link.example/x", "PHONE_NUMBER": "9000000000", "UK_NHS": "9000000000",
    "EMAIL_ADDRESS": "name@mail.example", "NUMBER": "500", "US_DRIVER_LICENSE": "500",
    "US_BANK_NUMBER": "50000000", "DATE_TIME": "10",
}  # fmt: skip
REAL_PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
REAL_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.IGNORECASE)

FAMILY_TO_TYPE = {
    "bank_account": "bank_kyc", "login_alert": "phishing_link", "utility_telecom": "utility_bill",
    "delivery": "courier", "government_tax": "phishing_link", "toll_fine": "phishing_link",
    "prize_lottery": "lottery_prize", "job_task": "job_internship", "investment_crypto": "investment",
    "family_impersonation": "family_emergency", "loan_debt": "loan_app", "police_legal": "authority_threat",
    "marketplace_shopping": "refund_support", "otp_theft": "bank_kyc", "tech_support": "refund_support",
}  # fmt: skip
LARGE_GROUP = 100
# Many people forwarded ordinary receipts to the smishing collection. A "scam" row is removed from
# training and validation when it reads like a receipt or notice AND offers no way to act on it
# (no link, phone, e-mail, and no sign found by the rules). Test labels are never touched.
READS_LIKE_A_RECEIPT = re.compile(
    r"(?i)\b(successful(ly)?|activated|validity|valid (for|till|until)|avl|bal(ance)?|debited|credited|recharged?|"
    r"dial \*|as requested|do not (share|respond|reveal)|beware|statement|e-?mandate|thank(s| you) for|otp is|"
    r"verification code|data (used|pack|balance)|bill (of|for|dated)|autopay|will be (picked|delivered)|out for delivery)\b"
)
KAVACH_LANGUAGES = ("english", "hindi", "hinglish")


def clean(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"<([A-Z_]+)>", lambda m: STAND_INS.get(m.group(1), " "), text)
    text = REAL_EMAIL.sub("name@mail.example", REAL_PHONE.sub("9000000000", text))
    return re.sub(r"[ \t]+", " ", text).strip()


def row(text: str, kind: str, source: str, origin: str, scam_type: str = "", pinned: str = "") -> Row:
    return {
        "text": clean(text),
        "kind": kind,
        "source": source,
        "origin": origin,
        "type": scam_type,
        "pinned": pinned,
    }


def public_sms() -> Iterator[Row]:
    kinds = {"safe": "genuine", "scam": "scam", "spam": "spam"}
    for name in ("train", "val", "test"):
        with (RAW / f"sms_{name}.csv").open(encoding="utf-8", newline="") as file:
            for r in csv.DictReader(file):
                # Its written and translated rows are left out, and so are the e-mails: they are long,
                # old and American, and a model would learn "looks like an e-mail" instead of "scam".
                if r["origin"] == "real" and r["source"] in ("imc2025", "mishra_soni", "ncsu"):
                    kind = kinds[r["label"]]
                    scam_type = FAMILY_TO_TYPE.get(r["family"], "other") if kind == "scam" else ""
                    yield row(r["text"], kind, r["source"], "real", scam_type)


def real_hindi() -> Iterator[Row]:
    """The few real Hindi messages, labelled by hand and used only for testing."""
    labels = json.loads((DATA / "hindi_labels.json").read_text(encoding="utf-8"))
    with (RAW / "imc25.csv").open(encoding="utf-8", errors="replace", newline="") as file:
        rows = list(csv.DictReader(file))
    for kind in ("scam", "genuine"):
        for number in labels[kind]:
            yield row(rows[number]["text"], kind, "imc2025_hindi", "real", pinned="test")


def bank_formats() -> Iterator[Row]:
    """Genuine Indian bank SMS formats with invented values. Different projects go to different splits."""
    for path in sorted(RAW.glob("ledger_*.json")):
        for r in json.loads(path.read_text(encoding="utf-8")):
            yield row(r["text"], "genuine", "bank_format_smsledger", "format", pinned="train")

    for text in re.findall(r'"((?:[^"\\\n]|\\.){40,})"', (RAW / "tvr.ts").read_text(encoding="utf-8")):
        if re.search(r"(?i)\b(rs|inr|a/c|otp)\b", text):
            yield row(json.loads(f'"{text}"'), "genuine", "bank_format_tvr", "format", pinned="val")

    with tarfile.open(RAW / "harsh.tar.gz") as archive:
        for member in archive.getmembers():
            if "fixtures" in member.name and member.name.endswith(".json"):
                handle = archive.extractfile(member)
                data = json.loads(handle.read()) if handle else {}
                if isinstance(data, dict) and isinstance(data.get("text"), str):
                    yield row(data["text"], "genuine", "bank_format_harsh", "format", pinned="train")

    omoi = (RAW / "omoi.ts").read_text(encoding="utf-8")
    for kind, body in re.findall(r"kind: '([^']+)',.*?body:\s*'([^']+)'", omoi, re.DOTALL):
        # These entries are deliberate fakes or traps, not messages a bank would send.
        if not re.search(r"(?i)phish|spoof|lottery|absurd|empty|bare phone|no sender|commercial|-p ", kind):
            yield row(body, "genuine", "bank_format_omoi", "format", pinned="test")


# Decided by project name before any of their messages were read. "test" projects stay unseen.
BANK_SPLITS = {
    "subwatch": "train", "tinward": "val",
    "akhilnarang": "test", "saurabhgupta": "test", "swaraj": "test", "xpenc": "test",
}  # fmt: skip
QUOTED = re.compile(
    r'"""(.{40,700}?)"""|"((?:[^"\\\n]|\\.){40,600})"|\'((?:[^\'\\\n]|\\.){40,600})\'|`([^`]{40,600})`',
    re.DOTALL,
)
MONEY = re.compile(r"(?i)(rs\.?|inr|₹)\s?\d")
BANK_WORDS = re.compile(r"(?i)debited|credited|spent|withdrawn|a/c|avl|upi|\bcard\b|otp")


def bank_projects() -> Iterator[Row]:
    """Example messages quoted in the test files of other bank SMS parsers."""
    for name, split in BANK_SPLITS.items():
        with tarfile.open(RAW / f"bank_{name}.tar.gz") as archive:
            for member in archive.getmembers():
                is_test = re.search(r"(?i)test|fixture|sample", member.name)
                if not is_test or not member.name.endswith(
                    (".kt", ".java", ".ts", ".py", ".json", ".dart", ".txt")
                ):
                    continue
                handle = archive.extractfile(member)
                code = handle.read().decode("utf-8", "replace") if handle else ""
                for groups in QUOTED.findall(code):
                    text = "".join(groups).replace("\\n", "\n").replace("\\", "")
                    if MONEY.search(text) and BANK_WORDS.search(text) and not re.search(r"[{}$]", text):
                        yield row(text, "genuine", f"bank_format_{name}", "format", pinned=split)


def synthetic() -> Iterator[Row]:
    with (RAW / "kavach.jsonl").open(encoding="utf-8") as file:
        for line in file:
            r = json.loads(line)
            parts = r["source"].split(":")
            verdict = json.loads(r["completion"])["verdict"]
            if parts[0] != "synthetic" or (len(parts) > 2 and parts[2] not in KAVACH_LANGUAGES):
                continue
            if verdict == "suspicious":  # unclear on purpose, so not a fair label either way
                continue
            text = r["prompt"].split("Message:", 1)[1]
            yield row(
                text,
                "scam" if verdict == "scam" else "genuine",
                "kavach_synthetic",
                "synthetic",
                pinned="train",
            )
    with (DATA / "handwritten.tsv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file, delimiter="\t"):
            kind = "scam" if r["label"] == "1" else "genuine"
            yield row(r["text"], kind, "handwritten", "synthetic", r["type"], pinned="train")


def without_exact_copies(rows: list[Row]) -> tuple[list[Row], Counter[str]]:
    """Two messages are copies when they match after hiding links and numbers."""
    dropped: Counter[str] = Counter()
    groups: dict[str, list[Row]] = defaultdict(list)
    for r in rows:
        r["language"] = str(detect_language(r["text"].lower()))
        values = [t.value for t in tokenise(normalise(r["text"]))]
        if r["language"] == "unknown" or len([v for v in values if not v.startswith("<")]) < 3:
            dropped["too short or another language"] += 1
            continue
        r["key"] = " ".join(values)
        groups[" ".join(v for v in values if not v.startswith("<"))].append(r)
    kept = []
    for same in groups.values():
        if len({r["kind"] for r in same}) > 1:
            dropped["copies with different labels"] += len(same)
            continue
        # Prefer the copy that is pinned to the test set, then a real one.
        same.sort(key=lambda r: (r["pinned"] != "test", r["origin"] != "real"))
        kept.append(same[0])
        dropped["exact copies"] += len(same) - 1
    return kept, dropped


def similar_pairs(rows: list[Row], least: float = 0.7) -> list[tuple[int, int, float]]:
    """Pairs of messages that share most of their letter patterns."""
    # Learned from the non-synthetic rows only, so new synthetic examples cannot move the split.
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(4, 4), min_df=2, dtype=np.float32)
    vectorizer.fit(r["key"] for r in rows if r["origin"] != "synthetic")
    matrix = vectorizer.transform(r["key"] for r in rows)
    pairs = []
    for start in range(0, len(rows), 1000):
        block = (matrix[start : start + 1000] @ matrix.T).tocoo()
        keep = (block.data >= least) & (block.row + start < block.col)
        pairs += zip(
            (block.row[keep] + start).tolist(),
            block.col[keep].tolist(),
            block.data[keep].tolist(),
            strict=True,
        )
    return sorted(pairs)


def assign_splits(rows: list[Row], pairs: list[tuple[int, int, float]], dropped: Counter[str]) -> list[Row]:
    """Similar real messages always land in the same split. Synthetic ones can only be in training."""
    made_up = [r["origin"] == "synthetic" for r in rows]
    parent = list(range(len(rows)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    near_copies: set[int] = set()
    for i, j, value in pairs:
        if made_up[i] or made_up[j]:
            continue
        parent[find(j)] = find(i)
        if value >= 0.9 and i not in near_copies and rows[j]["pinned"] == rows[i]["pinned"]:
            near_copies.add(j)
    dropped["near copies"] = len(near_copies)

    members: dict[int, list[Row]] = defaultdict(list)
    for index, r in enumerate(rows):
        r["cluster"] = find(index)
        if not made_up[index] and index not in near_copies:
            members[r["cluster"]].append(r)
    for same in members.values():
        pins = {r["pinned"] for r in same}
        # A repeatable coin toss that depends only on the messages themselves.
        draw = (
            int(hashlib.sha256(f"{SEED}{min(r['key'] for r in same)}".encode()).hexdigest()[:8], 16) / 2**32
        )
        if "test" in pins:
            split = "test"
        elif "val" in pins:
            split = "val"
        elif len(same) > LARGE_GROUP or pins == {"train"}:
            split = "train"  # one repeated scam template must not dominate the results
        else:
            split = "train" if draw < 0.7 else "val" if draw < 0.85 else "test"
        for r in same:
            r["split"] = "" if split != "train" and r["pinned"] == "train" else split

    for index, r in enumerate(rows):
        if made_up[index]:
            r["split"] = "train"
        elif index in near_copies:
            r["split"] = ""
    for i, j, _ in pairs:
        for one, other in ((i, j), (j, i)):
            if made_up[one] and not made_up[other] and rows[other]["split"] in ("val", "test"):
                rows[one]["split"] = ""
    kept = [r for r in rows if r["split"]]
    dropped["training-only rows too close to a val/test message"] = len(rows) - len(kept) - len(near_copies)
    return kept


def looks_mislabelled(r: Row) -> bool:
    if r["split"] == "test" or r["kind"] != "scam" or r["source"] != "imc2025":
        return False
    text = r["text"]
    if "9000000000" in text or "@" in text or "<link>" in r["key"] or not READS_LIKE_A_RECEIPT.search(text):
        return False
    message = normalise(text)
    return not combine(find_rule_signals(message, extract(message))[0]).signals


def freeze(rows: list[Row]) -> None:
    """The test set is fixed once. Any later change to it stops the run."""
    ids = sorted(r["id"] for r in rows if r["split"] == "test")
    digest = hashlib.sha256("\n".join(ids).encode()).hexdigest()
    path = DATA / "frozen_test.json"
    if path.exists() and json.loads(path.read_text(encoding="utf-8"))["sha256"] != digest:
        raise SystemExit("The test set changed. It is frozen so that results stay comparable.")
    write_json(path, {"messages": len(ids), "sha256": digest})


def main() -> None:
    rows = [*public_sms(), *real_hindi(), *bank_formats(), *bank_projects(), *synthetic()]
    collected = Counter(r["source"] for r in rows)
    rows, dropped = without_exact_copies(rows)
    rows = assign_splits(rows, similar_pairs(rows), dropped)
    genuine_looking = [r for r in rows if looks_mislabelled(r)]
    dropped["receipts reported as scams (train and validation only)"] = len(genuine_looking)
    removed = {id(r) for r in genuine_looking}
    rows = [r for r in rows if id(r) not in removed]
    for r in rows:
        r["id"] = hashlib.sha256(r["text"].encode()).hexdigest()[:16]
        del r["key"], r["pinned"]
    freeze(rows)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    with DATASET.open("w", encoding="utf-8", newline="\n") as file:
        file.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)

    sizes = Counter(r["cluster"] for r in rows)
    table: dict[str, dict[str, int]] = defaultdict(dict)
    for (split, kind, language, source), n in sorted(
        Counter((r["split"], r["kind"], r["language"], r["source"]) for r in rows).items()
    ):
        table[split][f"{kind} / {language} / {source}"] = n
    summary = {
        "collected": dict(collected), "dropped": dict(dropped), "kept": len(rows),
        "largest_group_of_similar_messages": max(sizes.values()), "splits": table,
    }  # fmt: skip
    write_json(PROCESSED.parent.parent / "reports/data_summary.json", summary)
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
