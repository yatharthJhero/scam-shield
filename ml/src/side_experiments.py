"""Two questions answered with separate public datasets. Neither model is shipped.

1. Links: how do the hand-written link rules do on known phishing links, and would a
   trained link model be better?
2. Jobs: does a model trained on fake job adverts help with fake job messages in India?
"""

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from urllib.parse import urlsplit

import numpy as np
import pyarrow.parquet as pq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline, make_pipeline

from common import RAW, REPORTS, SEED, read_dataset, write_json
from app.engine.extract import split_domain
from app.engine.pipeline import analyse
from app.engine.types import RiskLevel

csv.field_size_limit(10**8)


def text_model(**options: object) -> Pipeline:
    return make_pipeline(
        TfidfVectorizer(sublinear_tf=True, **options),
        LogisticRegression(alpha=0.25, class_weight="balanced", max_iter=1000),
    )


def rates(flagged: np.ndarray, y: np.ndarray) -> dict[str, float]:
    return {
        "caught": round(float(flagged[y == 1].mean()), 4),
        "false_alarms": round(float(flagged[y == 0].mean()), 4),
    }


def link_is_flagged(url: str) -> bool:
    return analyse(url[:2000]).level in (RiskLevel.HIGH, RiskLevel.SUSPICIOUS)


def links() -> dict[str, object]:
    tables = [
        pq.read_table(RAW / f"urls_{n}.parquet", columns=["url", "status"]).to_pydict()
        for n in ("train", "test")
    ]
    urls = [u for t in tables for u in t["url"]]
    y = np.array([s == "phishing" for t in tables for s in t["status"]], dtype=int)
    # The published split has the same websites on both sides, so split again by website.
    sites = [split_domain(urlsplit(u).hostname or "").top_domain_under_public_suffix or u for u in urls]
    train, test = next(GroupShuffleSplit(1, test_size=0.25, random_state=SEED).split(urls, y, sites))
    model = text_model(analyzer="char", ngram_range=(3, 5), max_features=50_000).fit(
        [urls[i] for i in train], y[train]
    )
    guesses = model.predict_proba([urls[i] for i in test])[:, 1]
    with ProcessPoolExecutor(3) as pool:
        ruled = np.array(list(pool.map(link_is_flagged, [urls[i] for i in test], chunksize=100)))
    genuine = [urls[i] for i in test if y[i] == 0]
    homepages = [f"https://{urlsplit(u).hostname}/" for u in genuine]
    www_removed = [u.replace("://www.", "://") for u in genuine]
    return {
        "test_links": len(test), "rules": rates(ruled, y[test]),
        "trained_link_model": {**rates(guesses >= 0.5, y[test]), "pr_auc": round(float(average_precision_score(y[test], guesses)), 4)},
        "shortcut_check": {
            "genuine_links_flagged": round(float((guesses[y[test] == 0] >= 0.5).mean()), 4),
            "same_links_without_www": round(float((model.predict_proba(www_removed)[:, 1] >= 0.5).mean()), 4),
            "their_home_pages": round(float((model.predict_proba(homepages)[:, 1] >= 0.5).mean()), 4),
        },
    }  # fmt: skip


def jobs() -> dict[str, object]:
    with (RAW / "jobs.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    texts = [
        " ".join(r[c] or "" for c in ("title", "description", "requirements", "benefits"))[:3000]
        for r in rows
    ]
    y = np.array([r["fraudulent"] == "1" for r in rows], dtype=int)
    # The same company text is repeated in many adverts, so keep each company on one side.
    groups = [r["company_profile"] or r["description"][:200] for r in rows]
    train, test = next(GroupShuffleSplit(1, test_size=0.25, random_state=SEED).split(texts, y, groups))
    model = text_model(min_df=3, max_features=20_000).fit([texts[i] for i in train], y[train])
    guesses = model.predict_proba([texts[i] for i in test])[:, 1]
    ours = [
        r
        for r in read_dataset()
        if r["source"] == "handwritten" and r["type"] in ("job_internship", "recruiter")
    ]
    mine = np.array([r["kind"] == "scam" for r in ours], dtype=int)
    return {
        "adverts": len(rows), "fake": int(y.sum()), "test_adverts": len(test),
        "on_adverts": {**rates(guesses >= 0.5, y[test]), "pr_auc": round(float(average_precision_score(y[test], guesses)), 4),
                       "share_that_is_fake": round(float(y[test].mean()), 4)},
        "on_our_written_indian_job_messages": {"messages": len(ours), **rates(model.predict_proba([r["text"] for r in ours])[:, 1] >= 0.5, mine)},
    }  # fmt: skip


def main() -> None:
    report = {"links": links(), "jobs": jobs()}
    write_json(REPORTS / "side_experiments.json", report)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
