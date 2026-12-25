"""Step 3: train TF-IDF + logistic regression, choose settings on validation data, export numbers.

The test set is never read here.
"""

import gzip
import itertools
import json
import time
from dataclasses import replace
from typing import Any

import numpy as np
from joblib import Parallel, delayed
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score

from common import REPORTS, read_dataset, write_json
from app.engine.model import MIN_WORDS, MODEL_FILE, Block, TextModel, char_features, word_features
from engine_runner import FLAGGED, points_for, prepare_all, verdict

VERSION = "tfidf-lr-1.0.0"
MAX_FALSE_ALARMS = 0.015  # of genuine validation messages
MAX_HINDI_FALSE_ALARMS = 0.05  # of genuine Hindi and Hinglish messages, in cross-validation
MAX_BANK_FALSE_ALARMS = 0.02  # of genuine bank messages, where a false alarm does the most harm
STRENGTHS = (1.0, 4.0, 16.0)
FEATURE_SETS = ("words", "characters", "both")


def vectorizers() -> tuple[TfidfVectorizer, TfidfVectorizer]:
    common: dict[str, Any] = {"min_df": 2, "sublinear_tf": True, "lowercase": False}
    return (
        TfidfVectorizer(analyzer=word_features, max_features=15_000, **common),
        TfidfVectorizer(analyzer=char_features, max_features=25_000, **common),
    )


def fit(matrix: csr_matrix, labels: np.ndarray, strength: float) -> LogisticRegression:
    return LogisticRegression(alpha=1 / strength, class_weight="balanced", max_iter=2000).fit(matrix, labels)


def export(words: TfidfVectorizer, chars: TfidfVectorizer, model: LogisticRegression) -> TextModel:
    split = len(words.vocabulary_)
    coefficients = model.coef_[0]

    def block(vectorizer: TfidfVectorizer, part: np.ndarray) -> Block:
        return Block(
            {
                f: (round(float(vectorizer.idf_[i]), 4), round(float(part[i]), 4))
                for f, i in vectorizer.vocabulary_.items()
            }
        )

    return TextModel(
        VERSION,
        float(model.intercept_[0]),
        block(words, coefficients[:split]),
        block(chars, coefficients[split:]),
        0.5,
        0,
    )


def train_text_model(values: list[list[str]], labels: np.ndarray, strength: float) -> TextModel:
    words, chars = vectorizers()
    matrix = hstack([words.fit_transform(values), chars.fit_transform(values)]).tocsr()
    return export(words, chars, fit(matrix, labels, strength))


def hindi_cross_validation(
    rows: list[dict[str, Any]], values: list[list[str]], labels: np.ndarray, strength: float
) -> tuple[list[int], np.ndarray]:
    """Honest guesses for the Hindi and Hinglish training rows, each made by a model that never saw it.

    There is no real Hindi in the validation set, so this is the only fair way to tune for it.
    """
    index = [i for i, r in enumerate(rows) if r["language"] != "english"]
    fold = {i: rows[i]["cluster"] % 4 for i in index}

    def guess(number: int) -> list[tuple[int, float]]:
        keep = [i for i in range(len(rows)) if fold.get(i) != number]
        model = train_text_model([values[i] for i in keep], labels[keep], strength)
        return [(i, model.probability(values[i])) for i in index if fold[i] == number]

    found = dict(pair for part in Parallel(n_jobs=4)(delayed(guess)(n) for n in range(4)) for pair in part)
    return index, np.array([found[i] for i in index])


def scores(flagged: np.ndarray, labels: np.ndarray) -> tuple[float, float]:
    """F1 and the share of genuine messages that were flagged."""
    hits, wrong = int((flagged & (labels == 1)).sum()), int((flagged & (labels == 0)).sum())
    f1 = 2 * hits / (hits + wrong + int((labels == 1).sum())) if hits else 0.0
    return f1, wrong / int((labels == 0).sum())


def main() -> None:
    began = time.perf_counter()
    rows = [r for r in read_dataset() if r["split"] in ("train", "val") and r["kind"] != "spam"]
    prepared = prepare_all(rows)
    labels = np.array([r["kind"] == "scam" for r in rows], dtype=int)
    in_train = np.array([r["split"] == "train" for r in rows])
    values = [p[2] for p in prepared]
    train_values = [v for v, t in zip(values, in_train, strict=True) if t]
    val_values = [v for v, t in zip(values, in_train, strict=True) if not t]
    val_prepared = [p for p, t in zip(prepared, in_train, strict=True) if not t]
    y_train, y_val = labels[in_train], labels[~in_train]

    words, chars = vectorizers()
    train_parts = {
        "words": words.fit_transform(train_values),
        "characters": chars.fit_transform(train_values),
    }
    val_parts = {"words": words.transform(val_values), "characters": chars.transform(val_values)}
    for parts in (train_parts, val_parts):
        parts["both"] = hstack([parts["words"], parts["characters"]]).tocsr()

    grid = list(itertools.product(FEATURE_SETS, STRENGTHS))
    fitted = Parallel(n_jobs=4)(delayed(fit)(train_parts[f], y_train, c) for f, c in grid)
    tried = [
        {
            "features": f,
            "C": c,
            "val_pr_auc": round(average_precision_score(y_val, m.predict_proba(val_parts[f])[:, 1]), 4),
        }
        for (f, c), m in zip(grid, fitted, strict=True)
    ]
    # The served format has both blocks, so the choice of C is made among the "both" models;
    # the other rows show whether the second block earns its place.
    best = max((t for t in tried if t["features"] == "both"), key=lambda t: t["val_pr_auc"])
    chosen = fitted[grid.index(("both", best["C"]))]
    model = export(words, chars, chosen)

    probabilities = np.array([model.probability(v) for v in val_values])
    gap = float(np.abs(probabilities - chosen.predict_proba(val_parts["both"])[:, 1]).max())
    if gap > 0.002:
        raise SystemExit(f"The exported model disagrees with scikit-learn by {gap}")

    def best_cut(candidates: Any) -> float:
        allowed = [(scores(probabilities >= t, y_val)[0], t) for t in candidates]
        return (
            max((f1, -t) for f1, t in allowed if scores(probabilities >= t, y_val)[1] <= MAX_FALSE_ALARMS)[1]
            * -1
        )

    cut = round(float(best_cut(np.arange(0.05, 1, 0.01))), 2)

    is_bank = np.array([r["source"].startswith("bank_format") for r in rows if r["split"] == "val"])
    alone_f1, alone_false_alarms = scores(probabilities >= cut, y_val)
    model_alone = {
        "f1": round(alone_f1, 4),
        "false_alarms": round(alone_false_alarms, 4),
        "bank_false_alarms": round(float((probabilities >= cut)[is_bank].mean()), 4),
    }

    train_rows = [r for r in rows if r["split"] == "train"]
    train_prepared = [p for p, t in zip(prepared, in_train, strict=True) if t]
    hindi, hindi_probabilities = hindi_cross_validation(train_rows, train_values, y_train, best["C"])
    fusion = []
    for start, max_points in itertools.product((0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9), (0, 25, 30, 35, 40)):
        option = replace(model, start=start, max_points=max_points)

        def flags(items: Any, guesses: np.ndarray, option: TextModel = option) -> np.ndarray:
            return np.array(
                [
                    verdict(p, points_for(option, p[2], float(guess), MIN_WORDS)).level in FLAGGED
                    for p, guess in zip(items, guesses, strict=True)
                ]
            )

        flagged = flags(val_prepared, probabilities)
        hindi_f1, hindi_false_alarms = scores(
            flags([train_prepared[i] for i in hindi], hindi_probabilities), y_train[hindi]
        )
        f1, false_alarms = scores(flagged, y_val)
        fusion.append(
            {
                "start": start,
                "max_points": max_points,
                "val_f1": round(f1, 4),
                "val_false_alarms": round(false_alarms, 4),
                "val_bank_false_alarms": round(float(flagged[is_bank].mean()), 4),
                "hindi_cv_f1": round(hindi_f1, 4),
                "hindi_cv_false_alarms": round(hindi_false_alarms, 4),
            }
        )
    limits = {
        "val_false_alarms": MAX_FALSE_ALARMS,
        "val_bank_false_alarms": MAX_BANK_FALSE_ALARMS,
        "hindi_cv_false_alarms": MAX_HINDI_FALSE_ALARMS,
    }
    allowed = [f for f in fusion if all(f[name] <= limit for name, limit in limits.items())]
    pick = max(allowed, key=lambda f: (f["val_f1"], f["start"]))
    model = replace(model, start=pick["start"], max_points=pick["max_points"])

    data = {
        "version": VERSION, "intercept": round(model.intercept, 6), "start": model.start, "max_points": model.max_points,
        "words": [[f, *w] for f, w in sorted(model.words.weights.items())],
        "chars": [[f, *w] for f, w in sorted(model.chars.weights.items())],
    }  # fmt: skip
    # mtime=0 and no file name: the same training run always gives the same bytes.
    MODEL_FILE.write_bytes(
        gzip.compress(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode(), mtime=0)
    )

    report = {
        "version": VERSION, "train_messages": int(in_train.sum()), "validation_messages": int((~in_train).sum()),
        "settings_tried": tried, "chosen_C": best["C"], "model_alone_cut": cut,
        "model_alone_validation": model_alone, "fusion_tried": fusion, "fusion_chosen": pick,
        "limits": limits, "largest_gap_to_scikit_learn": round(gap, 6),
    }  # fmt: skip
    write_json(REPORTS / "training.json", report)
    print(json.dumps({k: v for k, v in report.items() if k != "fusion_tried"}, indent=1))
    print("fusion:", *sorted(fusion, key=lambda f: -f["val_f1"])[:6], fusion[0], sep="\n  ")
    print(f"{MODEL_FILE.stat().st_size / 1e6:.2f} MB, {time.perf_counter() - began:.0f} s")


if __name__ == "__main__":
    main()
