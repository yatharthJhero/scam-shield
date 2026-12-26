# Learn this project

Read with the code open. Plan: day 1, parts 1 to 3. Day 2, parts 4 to 6. Day 3, part 7. Day 4, part 8. Then the exercises.

## 1. The project without technical words

Scammers send messages that frighten or tempt people: "your account will be blocked", "you got the job, pay the fee". A worried person pastes the message into our website. We look for the tricks, mark the words, explain each one and say what to do. We never say "this is safe", because we cannot know that.

Two helpers do the looking. One is a **checklist** written by hand (the rules). The other has **read thousands of messages** and learnt which wording scams use (the model). The checklist can explain itself. The model notices things nobody wrote down.

## 2. Map

| Where | What | Look at first |
|---|---|---|
| `frontend/src/app` | One folder per page | `page.tsx` |
| `frontend/src/components` | Parts of pages | `Checker.tsx`, `ResultView.tsx` |
| `frontend/src/lib` | Logic without looks | `api.ts`, `useCheck.ts`, `highlight.ts`, `image.ts` |
| `frontend/src/content` | All text in two languages | `strings.ts` |
| `backend/app/api` | The addresses the API answers | `analysis.py` |
| `backend/app/engine` | The thinking | `pipeline.py` |
| `backend/app/db` | Tables and queries | `models.py` |
| `backend/app/core` | Limits, passwords, errors | `rate_limit.py`, `redact.py` |
| `backend/tests` | Backend tests | `expected_cases.py` |
| `ml/src` | Data and training | `prepare.py`, `train.py`, `evaluate.py` |
| `.github/workflows/ci.yml` | Checks on every push | |

## 3. One message, all the way through

Message: `Your KYC has expired. Account will be blocked today. Update: http://sbi-kyc-update.example/login`

1. **`Checker.tsx`**: the user presses "Check now". `submit()` hands the text to `run()` from `useCheck()`.
2. **`useCheck.ts`**: shows "checking". After 4 seconds it says that the server is waking up. If the user starts a second check, the answer to the first is ignored (`latest`).
3. **`api.ts`**: `analyze()` sends the text with `fetch` to `POST /api/v1/analyze`.
4. **`middleware.py`**: `BodySizeLimit` refuses more than 32 KB. **`rate_limit.py`**: `limit_analyze()` allows 30 checks a minute.
5. **`schemas/api.py`**: `AnalyzeRequest` checks the shape. More than 5,000 characters gives error 422.
6. **`api/analysis.py`**: `analyze()` calls `_run()`, which calls `analyse()` in **`pipeline.py`**:
   - `normalise()` makes lower case text and remembers where each letter came from.
   - `extract()` finds the link.
   - `find_text_signals()` finds the known tricks. `check_url()` sees "sbi" in an address that is not SBI's.
   - `model_signal()` gives a probability of 0.998, which becomes 40 points.
   - `combine()` adds up:

   | Sign | Group | Points |
   |---|---|---|
   | `url_brand_mismatch` | url | 40 |
   | `wording_model` | model | 40 |
   | `kyc_problem` | account_claim | 22 |
   | `account_block_threat` | threat | 22 |
   | `url_sensitive_words` | url_minor | 16 |
   | `combo_account_link` | combo | 16 |
   | `urgency` | urgency | 9 |
   | `click_link` | contact | 9 |
   | **Total** | | **174** |

   High risk starts at 55, so this is High. The type is `bank_kyc`.
7. **`repository.py`**: `save_analysis()` stores the level, the type and the rule names. Not the message.
8. **`_build_response()`** makes the JSON. `next_steps()` in `advice.py` adds what to do.
9. **`ResultView.tsx`** shows it. `HighlightedMessage.tsx` uses `toSegments()` from **`highlight.ts`** to cut the message into marked and unmarked pieces.

Try it: run the API, open http://localhost:8000/docs and send the message there.

## 4. The parts

### Frontend
- **What:** the pages, made with React and Next.js.
- **Why:** React builds a page from small parts that update by themselves. Next.js adds pages, fast loading and easy hosting. TypeScript finds mistakes before running.
- **How here:** all pages are static files. Only the parts marked `"use client"` run code in the browser. `useLanguage()` gives every part the text in the chosen language.
- **What could go wrong:** two answers arriving in the wrong order (`latest` in `useCheck.ts`), marks shifted by emoji (`Array.from`), a sleeping server.
- **Alternative:** plain React with Vite. Simpler, but no static pages for search engines and no built-in proxy for the admin login.

### API
- **What:** a program that answers requests with JSON.
- **Why:** FastAPI checks inputs from type hints and writes its own documentation.
- **How here:** routes contain no decisions. They call the engine, which knows nothing about the web, so it can be tested alone and used by the training code.
- **What could go wrong:** huge inputs, floods of requests, messages in error logs. See `middleware.py`, `rate_limit.py` and `errors.py`.
- **Alternative:** Next.js API routes. One language less, but the engine and training would then be in different languages.

### Database
- **What:** four tables, see `models.py`.
- **Why:** statistics and feedback must survive a restart.
- **How here:** SQLAlchemy turns Python classes into tables. Alembic records every change to them. SQLite locally, PostgreSQL in production.
- **What could go wrong:** the two databases differ. SQLite forgot time zones, so times were 5½ hours off (`UtcDateTime`).
- **Alternative:** MongoDB. Our data has a fixed shape and relations, so SQL fits better.

### Security
- **What:** protecting the message, the admin and the server.
- **How here:** do not store what you do not need. Passwords are kept as Argon2id hashes: slow to compute on purpose, so guessing is slow. The login cookie cannot be read by scripts (`HttpOnly`) and is not sent from other websites (`SameSite=Strict`).
- **What could go wrong:** see the table in [SECURITY.md](SECURITY.md).
- **Alternative:** JWT tokens. They need no database look-up, but cannot simply be cancelled when you log out.

### Testing
- **What:** programs that check the program.
- **How here:** pytest for the engine and API, Vitest for frontend logic, Playwright for a real browser. `rule_cases.py` has examples that must and must not trigger each rule. `test_false_alarms.py` holds genuine messages that must stay quiet.
- **What could go wrong:** tests pass and the page is still wrong. The time zone bug was found by looking.
- **Alternative:** testing by hand. It does not scale to 48 rules in three languages.

### Deployment
- **What:** running it on other people's computers.
- **How here:** `render.yaml` describes the API. Vercel builds the website. GitHub Actions runs all checks on each push.
- **What could go wrong:** the free server sleeps. The page wakes it early (`wakeServer()`) and explains the wait.
- **Alternative:** one virtual server with Docker. More control, more work, and it costs money.

## 5. How the rules decide

Open `combine.py` (about 100 lines). The important ideas:

- **Points:** a stronger sign gives more.
- **Caps:** signs of the same group share a maximum.
- **Supporting signs:** "urgent" alone means nothing.
- **Floors:** asking for an OTP is High without anything else.
- **Combinations:** a threat, an authority and secrecy together tell the "digital arrest" story.

Then open `is_negated()` in `rules.py`. It is the difference between "share your OTP" and "never share your OTP".

## 6. The same code for training and the live site

`ml/src/train.py` imports `word_features()` and `char_features()` from `backend/app/engine/model.py`. If training cut words differently from the live site, the model would see unknown input and quietly get worse. This mistake is called *training-serving skew*.

## 7. Machine learning from zero

### The idea
We show the computer many messages with the right answer. It looks for numbers that separate the two groups. Then it answers for messages it has never seen.

### Text to numbers: TF-IDF
A computer cannot calculate with words, so each word gets a number:

- **TF (term frequency):** how often the word is in *this* message. We use 1 + log(count), so ten times is not ten times as important.
- **IDF (inverse document frequency):** how rare the word is in *all* messages. "your" is everywhere: 1.70 in our model. "blocked" is rarer: 4.05.

Multiply them, then scale the message so that long and short messages can be compared. We do this for words, for pairs of words ("has expired") and for pieces of 3 to 5 letters. The pieces help with spelling variants such as "bhejo" and "bhejiye".

### Deciding: logistic regression
Every feature gets a weight. Positive means "towards scam", negative means "towards genuine". Add up number × weight and a starting value (here −3.52). The result can be any number, so the function 1 / (1 + e^−x) squeezes it between 0 and 1.

In our model "blocked" has +1.11 and "lunch" has −0.71. A link has the largest weight by far, +18.65. Surprise: "kyc" alone has −0.58, because real bank messages also say KYC. This is why hand-written rules are still needed, and why weights should be looked at.

Training finds the weights that fit the examples best. A setting called `C` limits how extreme they may become. We tried 1, 4 and 16.

### Is it any good?
Think of 100 scams and 100 genuine messages.

- **Precision:** of the messages we warned about, how many were scams? Low precision means crying wolf.
- **Recall:** of the scams, how many did we catch?
- **F1:** one number that is high only when both are high.
- **False positive rate:** of the genuine messages, how many did we wrongly flag?
- **PR-AUC:** quality over all possible limits, not just one.

**Why not accuracy?** If 1 of 100 messages is a scam, a program that always says "genuine" is 99% accurate and useless.

### Thresholds
The model says 0.7. Is that a scam? You choose the limit. A low limit catches more and cries wolf more. It is a decision about people, not mathematics. We allowed at most 1.5% false alarms, and 2% on bank messages.

### Leakage
If the test has messages that are nearly the same as training messages, the model only remembers, and the score is too good. SMS scams are copied with small changes, so we group similar messages and keep each group on one side (`assign_splits()` in `prepare.py`).

### Three sets
- **Training:** to learn (11,194).
- **Validation:** to choose settings (2,051).
- **Test:** to measure at the end (2,353, plus 172 advertisements). Frozen. If you keep choosing with it, it becomes a second validation set. We looked four times and say so.

### Shortcuts
A model takes the easiest road, even a wrong one. Our link model learnt that "www." means honest, because of how the lists were collected. We found it by removing "www." and watching false alarms jump from 7% to 26%. We did not ship it.

## 8. Questions to answer aloud

1. Why can the model never cause "High risk" alone?
2. What happens to a pasted message after the answer is sent?
3. Why was the approach with the best F1 not chosen?
4. Where exactly is a link checked, and why is it never opened?
5. What happens if the database is down?

## 9. Exercises

Work on a branch: `git switch -c exercise`. Solutions are in [EXERCISE_SOLUTIONS.md](EXERCISE_SOLUTIONS.md). Try for at least 30 minutes first.

**1. Compute the results by hand.** We caught 1,019 scams, missed 369, flagged 23 genuine messages and left 942 alone. Calculate precision, recall, F1 and the false positive rate.
*Hint:* draw a table with two rows and two columns.

**2. Break the highlight.** In `highlight.ts` replace `Array.from(text)` with `text.split("")`. Run `npm test`. Which test fails and why? Put it back.
*Hint:* in the browser console compare `"😀".length` with `Array.from("😀").length`.

**3. Write a rule again.** On your branch, delete the rule `call_forwarding_code` from `rule_catalog.py`, but keep its tests. Run `pytest -q tests/test_rules.py` and watch them fail. Now write the rule yourself, in three languages, until they pass.
*Hint:* start with one pattern and `respects_negation=True`. Which scam message stays quiet, and why?

**4. Explain a miss.** Run `ml\run_all.py`, open `ml/data/processed/mistakes.jsonl` and pick five missed scams. For each, say whether a person could have known from the text alone.
*Hint:* links were removed by the authors of the data.

**5. A number from database to API.** Add `by_input_type` to `GET /stats`, showing how many checks were messages, links or QR codes.
*Hint:* three places: `repository.py`, `schemas/api.py` and a test.
