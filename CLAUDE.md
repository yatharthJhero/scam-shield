# Scam Shield: notes for coding sessions

Explains warning signs in messages, links and QR codes, in English and Hindi. Read `docs/PROGRESS.md` first.

## Commands (PowerShell, from the repository folder)
- API: `cd backend; .venv\Scripts\python -m uvicorn app.main:app --reload`
- Website: `cd frontend; npm run dev`
- Backend checks: `cd backend; .venv\Scripts\ruff check .; .venv\Scripts\python -m mypy app; .venv\Scripts\python -m pytest -q`
- Frontend checks: `cd frontend; npm run lint; npm run typecheck; npm test`
- Browser tests: `cd frontend; $env:NEXT_PUBLIC_API_URL="http://localhost:8200"; npm run build; npm run e2e`
- All ML results: `backend\.venv\Scripts\python ml\run_all.py`

## Rules that must not be broken
- Never tell a user that something is safe, verified or genuine.
- Never store or log a message without consent. Never open a submitted link.
- A false alarm on a genuine bank message is a serious bug. Add it to `backend/tests/test_false_alarms.py`.
- Every reason shown must be a `Signal` that changed the score.
- A new rule needs English and Hindi text and two positive and two negative cases in `backend/tests/rule_cases.py`.
- Facts about India need an official source in `docs/SOURCES.md`.
- Never change the frozen test set or tune on it. Numbers in documents come from `ml/reports`.
- After changing rules, run `ml/run_all.py`, because the reports depend on them.

## Good to know
- Read the guides in `frontend/node_modules/next/dist/docs` before using a Next.js feature.
- Hindi: Python's `\b` does not work after vowel signs. Use `compile_pattern` in `rules.py`.
- Positions are Unicode characters. Use `Array.from` in JavaScript.
