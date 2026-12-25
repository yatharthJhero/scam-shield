# Architecture

```mermaid
flowchart LR
  U[Browser] -->|text only| API[FastAPI on Render]
  U -->|pages| W[Next.js on Vercel]
  U -->|/backend/admin| W -->|admin calls| API
  API --> E[Engine]
  E --> M[(model.json.gz)]
  API -->|result, never the text| DB[(PostgreSQL)]
```

The browser reads QR codes and screenshots itself, so only text is sent.

## Folders

| Folder | Job |
|---|---|
| `frontend/src/app` | One folder per page |
| `frontend/src/components` | What the pages are made of |
| `frontend/src/lib` | API calls, highlighting, image reading, language |
| `frontend/src/content` | All text, English and Hindi |
| `backend/app/api` | Routes only: read the request, call the engine, shape the answer |
| `backend/app/engine` | The analysis. No web or database code |
| `backend/app/db` | Tables and queries |
| `backend/app/core` | Settings, errors, limits, passwords, redaction |
| `backend/app/schemas` | Shape and size limits of every request and answer |
| `ml/src` | Download, clean, train, evaluate |

## The engine, step by step

`analyse()` in `backend/app/engine/pipeline.py` runs these in order.

| Step | File | What it does |
|---|---|---|
| 1 Normalise | `normalise.py` | Lower case, look-alike letters, hidden characters. Remembers where each letter came from |
| 2 Language | `language.py` | English, Hindi or Hinglish |
| 3 Extract | `extract.py` | Links, UPI codes, phone numbers, amounts |
| 4 Rules | `rules.py`, `rule_catalog.py` | Finds known tricks; ignores "never share your OTP" |
| 5 Links and UPI | `urls.py`, `upi.py` | Look-alike names, short links, payment details |
| 6 Model | `model.py` | Compares the wording with known scams |
| 7 Combine | `combine.py` | Adds the points and picks level and type |
| 8 Advice | `advice.py` | Summary and next steps in the chosen language |

Every sign is a `Signal` (see `types.py`). Only signals change the score, and every signal that counted is shown to the user.

## API

All paths start with `/api/v1`. Full description with examples: `/docs` on the running server.

| Method and path | Purpose | Limit |
|---|---|---|
| `GET /health` | Is it running? Versions of engine and model | none |
| `POST /analyze` | Check a message, link or QR content | 30 a minute per address |
| `POST /analyze/job` | Check a job offer | 30 a minute per address, shared with the one above |
| `POST /feedback` | Was the result correct? | same |
| `GET /stats` | Anonymous totals | 30 a minute per address |
| `POST /admin/login`, `POST /admin/logout`, `GET /admin/me` | Admin session | login: 5 a minute per address, 20 in total |
| `GET /admin/feedback` | List with pages and filters | login needed |
| `PATCH /admin/feedback/{id}` | Mark as reviewed or dismissed | login needed |

Every error has the same shape: a short code for programs and a sentence for people.

## Database

```mermaid
erDiagram
  analyses ||--o| feedback : "has at most one"
  admin_users ||--o{ admin_sessions : opens
  analyses {
    uuid id
    datetime created_at
    string input_type
    string language
    string risk_level
    string scam_type
    json rule_ids
    string engine_version
    string model_version
    int processing_ms
  }
  feedback {
    uuid id
    uuid analysis_id
    string verdict
    text redacted_text "only with consent"
    datetime consent_given_at
    string status
    datetime created_at
  }
```

`analyses` has **no column for the message**. `feedback.redacted_text` is filled only when the user ticks the box, after `redact()` removed personal details. `admin_sessions` stores a hash of the login token, not the token. Changes to tables are made with Alembic (`backend/alembic/versions`).

## Measured speed

On the development laptop, which was busy with other programs. Production on 0.1 CPU will be slower, and **has not been measured**.

- Engine alone: median 1.3 ms, 95% within 4.6 ms.
- Whole request over HTTP with SQLite (`backend/load_test.py`, 10 seconds each):

| Users at once | Requests a second | Median | 95% within | Errors |
|---|---|---|---|---|
| 1 | 35 | 11 ms | 109 ms | 0 |
| 5 | 46 | 97 ms | 278 ms | 0 |
| 20 | 42 | 401 ms | 997 ms | 0 |

- One API process used 108 MB of memory during an earlier run.

Page speed of the start page with Lighthouse on this laptop, simulating a phone on a slow network: performance 88 and accessibility 100 out of 100, main text after 3.1 seconds, 328 KB in total. Before the Hindi fonts were loaded only when needed, it was 76, 4.2 seconds and 457 KB.
