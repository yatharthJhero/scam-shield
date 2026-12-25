# Scam Shield

Paste a suspicious message, link, QR code or screenshot. Scam Shield shows the warning signs it found, marks the exact words, and says what to do next, in English or Hindi. Made for people in India.

It never says that a message is safe, because no tool can know that.

[![CI](https://github.com/yatharthJhero/scam-shield/actions/workflows/ci.yml/badge.svg)](https://github.com/yatharthJhero/scam-shield/actions/workflows/ci.yml)

![A fake bank message is explained: High risk, what to do now, and the reasons linked to marked words](docs/images/result-desktop.png)

**Live website:** not online yet. The steps are in [docs/NEEDS_ME.md](docs/NEEDS_ME.md).

## What it does

- Checks messages, links, UPI QR codes and screenshots. Pictures are read inside the browser and never uploaded.
- Checks job and internship offers, including fee, salary and e-mail address.
- Explains every reason that raised the risk.
- Helps people who already paid: 1930, the bank, proof.
- Lets users report a wrong result. An admin page reviews the reports.

## How well does it work?

Measured on 1,388 reported scams and 965 genuine messages that were kept apart from training.

| Approach | Precision | Recall | F1 | False alarms |
|---|---|---|---|---|
| Rules only | 98.8% | 12.0% | 0.213 | 0.2% |
| Model only | 98.8% | 81.6% | 0.893 | 1.5% |
| **Rules + model (used)** | 97.8% | 73.3% | 0.838 | 2.4% |

It misses about one scam in four. It warned about 1 of 167 genuine Indian bank message formats. **Hindi is the weakest part:** 6 of 28 genuine Hindi messages were flagged, and there is little real data. The model alone has a better F1, but on validation data it flagged 4.9% of genuine bank messages, against none for the combination. Details: [model card](docs/MODEL_CARD.md).

## How it works

```
text → normalise → language → extract links and UPI → rules + link checks + model → combine → explain
```

About 50 written rules find known tricks and explain them. A small model (TF-IDF and logistic regression, 0.29 MB, plain Python) recognises scam-like wording. The model can never cause "High risk" alone.

| Part | Built with |
|---|---|
| Website | Next.js, TypeScript, Tailwind CSS, jsQR, Tesseract.js |
| API | FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL (SQLite locally) |
| Machine learning | scikit-learn for training only |
| Tests | pytest, Vitest, Playwright with axe accessibility checks, GitHub Actions |

## Run it on Windows

You need Python 3.12 and Node.js 24. Open PowerShell in this folder.

**Window 1, the API:**

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m alembic upgrade head
.venv\Scripts\python -m uvicorn app.main:app --reload
```

**Window 2, the website:**

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. The API description is at http://localhost:8000/docs. For the admin page, run `.venv\Scripts\python -m app.create_admin` in `backend`.

## Tests

```powershell
cd backend
.venv\Scripts\ruff check .
.venv\Scripts\python -m mypy app
.venv\Scripts\python -m pytest -q
```

```powershell
cd frontend
npm run lint
npm run typecheck
npm test
$env:NEXT_PUBLIC_API_URL = "http://localhost:8200"
npm run build
npm run e2e        # uses the installed Chrome
```

Train the model and rebuild every result (downloads about 100 MB the first time):

```powershell
backend\.venv\Scripts\python -m pip install -r ml\requirements.txt
backend\.venv\Scripts\python ml\run_all.py
```

Load test, only against this computer:

```powershell
cd backend
$env:ANALYZE_PER_MINUTE = "1000000"; $env:GLOBAL_ANALYZE_PER_MINUTE = "1000000"
.venv\Scripts\python -m uvicorn app.main:app     # then, in a second window:
.venv\Scripts\python load_test.py
```

## Documents

[Architecture](docs/ARCHITECTURE.md) · [Decisions](docs/DECISIONS.md) · [Data](docs/DATA.md) · [Model card](docs/MODEL_CARD.md) · [Security](docs/SECURITY.md) · [Problems and lessons](docs/CHALLENGES.md) · [Sources of facts](docs/SOURCES.md) · [Learn this project](docs/LEARN_THIS_PROJECT.md)

## Limits

- It cannot check who sent a message or whether a website is honest.
- It misses new and carefully written scams. A known gap: messages that ask you to dial a call forwarding code such as `*401*`.
- It is a student project, not run by the government, a bank or the police. It was built with the help of an AI coding assistant.

**Lost money? Call 1930 and tell your bank.**

## Data credits

The model was trained on data under CC BY 4.0 and MIT licences, listed in [docs/DATA.md](docs/DATA.md).
