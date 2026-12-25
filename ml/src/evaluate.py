"""Step 4: compare every approach on the same frozen test set and write the reports.

Nothing is chosen here. All settings come from train.py, which used validation data.
"""

import gc
import json
import statistics
import time
import tracemalloc
from dataclasses import replace
from typing import Any

import numpy as np
from sklearn.metrics import average_precision_score

from common import PROCESSED, REPORTS, SEED, read_dataset, write_json
from app.engine.model import MIN_WORDS, MODEL_FILE, TextModel, load_model
from app.engine.pipeline import analyse
from app.engine.types import RiskLevel
from engine_runner import FLAGGED, points_for, prepare_all, verdict
from train import train_text_model

Row = dict[str, Any]


def measure(rows: list[Row], flagged: np.ndarray, score: np.ndarray | None = None) -> dict[str, Any]:
    scam = np.array([r["kind"] == "scam" for r in rows])
    tp, fp = int((flagged & scam).sum()), int((flagged & ~scam).sum())
    fn, tn = int((~flagged & scam).sum()), int((~flagged & ~scam).sum())
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    result: dict[str, Any] = {
        "precision": precision, "recall": recall, "f1": 2 * tp / (2 * tp + fp + fn) if tp else 0.0,
        "false_positive_rate": fp / (fp + tn) if fp + tn else None,
        "confusion": {"caught": tp, "missed": fn, "false_alarms": fp, "correctly_quiet": tn},
    }  # fmt: skip
    if score is not None and scam.any() and not scam.all():
        result["pr_auc"] = float(average_precision_score(scam, score))
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in result.items()}


def f1_range(rows: list[Row], flagged: np.ndarray, rounds: int = 500) -> list[float]:
    """95% range for F1, resampling whole groups of similar messages rather than single ones."""
    scam = np.array([r["kind"] == "scam" for r in rows])
    _, group = np.unique([r["cluster"] for r in rows], return_inverse=True)
    count = group.max() + 1
    tp, fp, fn = (
        np.bincount(group, mask, count) for mask in (flagged & scam, flagged & ~scam, ~flagged & scam)
    )
    picks = np.random.default_rng(SEED).multinomial(count, np.full(count, 1 / count), rounds)
    totals = [picks @ part for part in (tp, fp, fn)]
    values = 2 * totals[0] / (2 * totals[0] + totals[1] + totals[2])
    return [round(float(x), 4) for x in np.percentile(values, [2.5, 97.5])]


def speed(rows: list[Row]) -> dict[str, float]:
    texts = [r["text"] for r in rows[:: max(1, len(rows) // 400)]]
    analyse(texts[0])  # load the model first
    times = []
    for text in texts:
        began = time.perf_counter()
        analyse(text)
        times.append((time.perf_counter() - began) * 1000)
    times.sort()
    return {
        "median_ms": round(statistics.median(times), 2),
        "p95_ms": round(times[int(len(times) * 0.95)], 2),
    }


def model_memory() -> float:
    load_model.cache_clear()
    gc.collect()
    tracemalloc.start()
    load_model()
    size = tracemalloc.get_traced_memory()[0] / 1e6
    tracemalloc.stop()
    return round(size, 1)


def shortcut_checks(model: TextModel, test: list[Row], train: list[Row], cut: float) -> dict[str, Any]:
    """Is the model reading the message, or a side effect of how the data was collected?"""
    values = [r["values"] for r in test]
    scam = np.array([r["kind"] == "scam" for r in test])

    def share(changed: list[list[str]], mask: np.ndarray) -> float:
        hits = [model.probability(v) >= cut for v, m in zip(changed, mask, strict=True) if m]
        return round(sum(hits) / len(hits), 4)

    bare = [[t for t in v if not t.startswith("<")] for v in values]
    with_link = [[*v, "<link>"] for v in values]
    result: dict[str, Any] = {
        "genuine_flagged": share(values, ~scam),
        "genuine_flagged_after_adding_a_link": share(with_link, ~scam),
        "scams_caught": share(values, scam),
        "scams_caught_without_links_and_numbers": share(bare, scam),
    }
    labels = np.array([r["kind"] == "scam" for r in train], dtype=int)
    real = np.array([r["origin"] != "synthetic" for r in train])
    no_synthetic = train_text_model(
        [r["values"] for r, m in zip(train, real, strict=True) if m], labels[real], 4.0
    )
    keep = np.array([r["source"] != "ncsu" for r in train])
    no_ncsu = train_text_model(
        [r["values"] for r, m in zip(train, keep, strict=True) if m], labels[keep], 4.0
    )
    ncsu = [v for v, r in zip(values, test, strict=True) if r["source"] == "ncsu"]
    result["ncsu_scams_caught"] = round(float(np.mean([model.probability(v) >= cut for v in ncsu])), 4)
    result["ncsu_scams_caught_when_that_source_was_never_seen"] = round(
        float(np.mean([no_ncsu.probability(v) >= cut for v in ncsu])), 4
    )
    indian = [i for i, r in enumerate(test) if r["language"] != "english"]
    subset = [test[i] for i in indian]
    for name, option in (("with", model), ("without", no_synthetic)):
        flags = np.array([option.probability(values[i]) >= cut for i in indian])
        result[f"hindi_and_hinglish_{name}_synthetic_training_data"] = measure(subset, flags)
    return result


def percent(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"


def write_markdown(report: dict[str, Any]) -> None:
    lines = [
        "# Results on the frozen test set", "",
        "Made by `ml/src/evaluate.py`. Do not edit by hand. *Flagged* means the level was Suspicious or High risk.", "",
        f"{report['test']['scam']} scam reports and {report['test']['genuine']} genuine messages. No synthetic messages.", "",
        "| Approach | Precision | Recall | F1 (95% range) | PR-AUC | False alarms |", "|---|---|---|---|---|---|",
    ]  # fmt: skip
    for name, m in report["approaches"].items():
        low, high = m["f1_range"]
        lines.append(
            f"| {name} | {percent(m['precision'])} | {percent(m['recall'])} | {m['f1']:.3f} ({low:.3f} to {high:.3f}) "
            f"| {m.get('pr_auc', 0):.3f} | {percent(m['false_positive_rate'])} |"
        )
    chosen = report["approaches"]["Rules + model"]["confusion"]
    lines += [
        "", "## Confusion matrix: rules + model", "", "| | Flagged | Not flagged |", "|---|---|---|",
        f"| Scam | {chosen['caught']} | {chosen['missed']} |",
        f"| Genuine | {chosen['false_alarms']} | {chosen['correctly_quiet']} |",
    ]  # fmt: skip
    for title, part in (("By language", "by_language"), ("Genuine messages by source", "genuine_by_source")):
        lines += [
            "",
            f"## {title}",
            "",
            "| Group | Scams | Caught | Genuine | False alarms | Called High risk |",
            "|---|---|---|---|---|---|",
        ]
        for name, m in report[part].items():
            c = m["confusion"]
            scams, genuine = c["caught"] + c["missed"], c["false_alarms"] + c["correctly_quiet"]
            lines.append(
                f"| {name} | {scams} | {percent(m['recall'])} | {genuine} | {percent(m['false_positive_rate'])} | {m['genuine_called_high']} |"
            )
    lines += [
        "",
        "## Scams caught, by type",
        "",
        "| Type (label from the dataset) | Messages | Rules | Rules + model |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| {n} | {m['messages']} | {percent(m['rules'])} | {percent(m['rules_and_model'])} |"
        for n, m in report["by_type"].items()
    ]
    lines += [
        "",
        f"Advertising (neither scam nor genuine): {percent(report['advertising_flagged'])} of {report['test']['spam']} flagged.",
        "",
    ]
    (REPORTS / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main() -> None:
    everything = read_dataset()
    training = json.loads((REPORTS / "training.json").read_text(encoding="utf-8"))
    cut = training["model_alone_cut"]
    model = load_model()
    assert model is not None

    rows = [r for r in everything if r["split"] == "test"]
    prepared = prepare_all(rows)
    probabilities = np.array([model.probability(p[2]) for p in prepared])
    rule_verdicts = [verdict(p) for p in prepared]
    combined = [
        verdict(p, points_for(model, p[2], float(pr), MIN_WORDS))
        for p, pr in zip(prepared, probabilities, strict=True)
    ]
    for r, p in zip(rows, prepared, strict=True):
        r["values"] = p[2]
    main_mask = np.array([r["kind"] != "spam" for r in rows])
    test = [r for r, m in zip(rows, main_mask, strict=True) if m]

    rules_flag = np.array([v.level in FLAGGED for v in rule_verdicts])
    model_flag = probabilities >= cut
    both_flag = np.array([v.level in FLAGGED for v in combined])
    high = np.array([v.level is RiskLevel.HIGH for v in combined])
    # Ranking score for PR-AUC: the model's probability breaks ties between equal rule scores.
    both_score = np.array([v.score for v in combined]) + probabilities
    approaches = {
        "Flag everything (baseline)": (np.ones(len(rows), dtype=bool), np.ones(len(rows))),
        "Rules only": (rules_flag, np.array([float(v.score) for v in rule_verdicts])),
        "Model only": (model_flag, probabilities),
        "Rules + model": (both_flag, both_score),
    }

    report: dict[str, Any] = {
        "engine": "rules + " + model.version,
        "test": {k: sum(r["kind"] == k for r in rows) for k in ("scam", "genuine", "spam")},
        "approaches": {
            name: {
                **measure(test, flag[main_mask], score[main_mask]),
                "f1_range": f1_range(test, flag[main_mask]),
            }
            for name, (flag, score) in approaches.items()
        },
        "advertising_flagged": round(float(both_flag[~main_mask].mean()), 4),
    }

    def part(select: Any) -> dict[str, Any]:
        index = [i for i, r in enumerate(rows) if r["kind"] != "spam" and select(r)]
        subset = [rows[i] for i in index]
        called_high = sum(bool(high[i]) and rows[i]["kind"] == "genuine" for i in index)
        return {**measure(subset, both_flag[index]), "genuine_called_high": called_high}

    report["by_language"] = {
        name: part(lambda r, n=name: r["language"] == n) for name in ("english", "hindi", "hinglish")
    }
    sources = sorted({r["source"] for r in rows if r["kind"] == "genuine"})
    report["genuine_by_source"] = {
        s: part(lambda r, n=s: r["source"] == n and r["kind"] == "genuine") for s in sources
    }
    report["by_type"] = {}
    for scam_type in sorted({r["type"] for r in rows if r["kind"] == "scam" and r["type"]}):
        index = [i for i, r in enumerate(rows) if r["kind"] == "scam" and r["type"] == scam_type]
        report["by_type"][scam_type] = {
            "messages": len(index), "rules": round(float(rules_flag[index].mean()), 4),
            "rules_and_model": round(float(both_flag[index].mean()), 4),
        }  # fmt: skip

    train = [r for r in everything if r["split"] == "train" and r["kind"] != "spam"]
    for r, p in zip(train, prepare_all(train), strict=True):
        r["values"] = p[2]
    report["shortcut_checks"] = shortcut_checks(replace(model), test, train, cut)
    report["cost"] = {
        "whole_analysis": speed(test), "model_file_mb": round(MODEL_FILE.stat().st_size / 1e6, 2),
        "model_memory_mb": model_memory(),
    }  # fmt: skip
    write_json(REPORTS / "results.json", report)
    write_markdown(report)

    # Message texts stay on this computer (this folder is not committed). Used for error analysis.
    with (PROCESSED / "mistakes.jsonl").open("w", encoding="utf-8", newline="\n") as file:
        for r, v, p, is_flagged in zip(rows, combined, probabilities, both_flag, strict=True):
            if r["kind"] != "spam" and is_flagged != (r["kind"] == "scam"):
                shown = {k: r[k] for k in ("text", "kind", "source", "language", "type")}
                line = {
                    **shown,
                    "level": v.level,
                    "p": round(float(p), 3),
                    "signals": [s.id for s in v.signals],
                }
                file.write(json.dumps(line, ensure_ascii=False) + "\n")
    print((REPORTS / "RESULTS.md").read_text(encoding="utf-8"))
    print(json.dumps({"shortcuts": report["shortcut_checks"], "cost": report["cost"]}, indent=1))


if __name__ == "__main__":
    main()
