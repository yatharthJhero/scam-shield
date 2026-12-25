"""Step 1: download the public datasets, each pinned to one exact version and checksum."""

import hashlib
import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from common import DATA, RAW, write_json

HF = "https://huggingface.co/datasets"
GH = "https://raw.githubusercontent.com"
RASHEQ = f"{HF}/rasheq/scam-shield-sms/resolve/596ea9aab799041e8629e77b22e43909c008bc36"
URLS = f"{HF}/pirocheto/phishing-url/resolve/1375d450d4540205ac11781b807249c9509739cd/data"
LEDGER = f"{GH}/safwanpp/smsledger/8e0bbba570d7e7c1d77b55982fec891439e7a857/corpus"

FILES = {
    "sms_train.csv": f"{RASHEQ}/train.csv",
    "sms_val.csv": f"{RASHEQ}/val.csv",
    "sms_test.csv": f"{RASHEQ}/test.csv",
    "imc25.csv": f"{GH}/reportsmishing/Smishing-Dataset-IMC25/a6175560b57387199871e51fbef6bc523d2516b4/dataset/final_dataset_output.csv",
    "kavach.jsonl": f"{HF}/rajehsravi332/kavach-india-scam-sms/resolve/77f182bfc542bb3cb551e816908233816ee4e699/train_combined.jsonl",
    "urls_train.parquet": f"{URLS}/train.parquet",
    "urls_test.parquet": f"{URLS}/test.parquet",
    "jobs.csv": f"{HF}/victor/real-or-fake-fake-jobposting-prediction/resolve/a751f55136a26da3c36e26aa207a9e187ca24b45/fake_job_postings.csv",
    "harsh.tar.gz": "https://codeload.github.com/harshsingh-io/indian-bank-sms-parser/tar.gz/e5363133cb41d8bf5f0ddf2c1ab1231dade89bb3",
    "tvr.ts": f"{GH}/TVRCloud/indian-bank-sms-parser/509ebd1d0c5ab862061c44a45ed53fb253948a9c/test/parser.test.ts",
    "omoi.ts": f"{GH}/abhirajsinha/omoi-sms-parser/7a865eeae0f23abc826bdb783fc7ccc48ca95915/src/corpus.ts",
    **{f"ledger_{b}.json": f"{LEDGER}/{b}.json" for b in ("federal", "hdfc", "icici", "sbi-card", "sbi")},
}
# More projects with genuine bank SMS formats in their tests: name -> (repository, commit).
BANK_PROJECTS = {
    "subwatch": ("NAMAN-VERMA-02/subwatch", "1e26c6ef16ff20655ba3d152ec6fab2122628c8d"),
    "tinward": ("theohalden/Tinward", "da2fdd21c61b46d79ed37e5cfe573aa7dd0dcb63"),
    "akhilnarang": ("akhilnarang/bank-sms-parser", "e8c48b4c804067842d6018919d6f530727bb60ba"),
    "saurabhgupta": ("saurabhgupta050890/transaction-sms-parser", "0eb6e6ff78e30f11d7b24d451e563e237898dcd7"),
    "swaraj": ("swaraj429/fireflyIII-sms-auto-scanner", "6c57513c0dd3592948887ea331f185c5ff9226fe"),
    "xpenc": ("PATILYASHH/XPENC", "0da0dcc6bda4e7e0f7e30419eac55f104fe1c41d"),
}
FILES |= {
    f"bank_{name}.tar.gz": f"https://codeload.github.com/{repository}/tar.gz/{commit}"
    for name, (repository, commit) in BANK_PROJECTS.items()
}
LOCK = DATA / "checksums.json"


def fetch(name: str) -> tuple[str, str]:
    path = RAW / name
    if not path.exists():
        with urllib.request.urlopen(FILES[name], timeout=120) as response:
            path.write_bytes(response.read())
    return name, hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    known = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    with ThreadPoolExecutor(6) as pool:
        found = dict(pool.map(fetch, FILES))
    changed = [
        n for n, digest in found.items() if known.get(n, digest) != digest and not n.endswith(".tar.gz")
    ]
    if (
        changed
    ):  # GitHub may compress an archive differently over time, so archives are pinned by commit instead
        raise SystemExit(f"These files are not the version this project was built with: {changed}")
    if not known:
        write_json(LOCK, dict(sorted(found.items())))
    print(f"{len(found)} files ready in {RAW}")


if __name__ == "__main__":
    main()
