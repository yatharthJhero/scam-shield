# Progress

Read this first when starting a new session, then `git log`.

## Milestones
- [x] 1 Rules-based product: engine, API, checker page, QR, CI, deployment files
- [x] 2 ML system: data, training, evaluation, integrated into the engine
- [x] 3 Full features: OCR, job checker, feedback, statistics, admin, Learn, Help Now, Hindi
- [ ] 4 Production quality: done except going online, which needs logins (see NEEDS_ME.md)
- [x] 5 Interview preparation documents

## Done
- Engine with rules, URL and UPI checks and one small text model (`backend/app/engine`)
- API with database, feedback, statistics and admin login (`backend/app/api`)
- ML pipeline, frozen test set and reports (`ml`, one command: `ml/run_all.py`)
- Website: checker, job check, Learn, Help now, Insights, About, Admin, in English and Hindi
- Browser and accessibility tests on desktop and phone sizes (`frontend/e2e`)

## Exact next step
- Nothing left to build. Put it online with docs/NEEDS_ME.md, then add the address to README.md
- Added on 26 December 2026: call forwarding scams, and the "or else" fix (problem 13 in CHALLENGES.md)
- Ideas: more real Hindi data, a fresh test set
