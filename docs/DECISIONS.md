# Decisions

Each entry says what was chosen, why, and what it costs.

## Product

**Never say "safe".** The best result is "No strong warning signs found". No tool can prove a message is honest, and a wrong "safe" does the most harm. The interface has no green result. `frontend/tests/strings.test.ts` checks the wording.

**A fourth result, "Not enough information".** "Hello" is neither a scam nor clean. Saying so is more honest than guessing.

**Show a level, not a percentage.** The score is a sum of points, not a probability. "87% scam" would look more exact than it is.

**Pictures stay on the device.** QR codes (`jsQR`) and screenshots (`tesseract.js`) are read in the browser. It is private and costs the server nothing. The price is a download of several MB the first time a screenshot is read, and reading that is not perfect, so the user can edit the text first.

## Engine

**Rules plus a small model.** Rules explain themselves and catch Indian scams that public data lacks. The model catches wording that nobody wrote a rule for. Neither was good enough alone, see [MODEL_CARD.md](MODEL_CARD.md).

**Rules are data.** Each `Rule` in `rule_catalog.py` has an ID, group, weight, patterns by language, and texts in both languages. A test fails when a rule has fewer than two positive and two negative examples.

**How the score works** (`combine.py`):

```
score = sum over groups of min(points in the group, cap of the group)
High risk: 55 or more.  Suspicious: 25 or more.
```

- *Caps* stop ten versions of the same sign from adding up.
- *Supporting* signs, such as urgency, count only beside another sign. Honest messages are urgent too.
- *Floors:* some signs are enough alone. Asking for an OTP is always High.
- *Combinations* add points when signs together tell a known story, such as job plus fee.

**The model is one more sign, limited to 40 points.** So everything that changes the score can be shown as a reason, and High always needs evidence from a rule. The two numbers (start at probability 0.3, at most 40 points) were chosen on validation data: best F1 with at most 1.5% false alarms, 2% on bank messages and 5% on Hindi.

**The model cannot warn alone when the message asks for nothing.** A bank receipt sounds like a scam that copies a receipt. The difference is that the scam wants a click, a call or a reply.

**The model file is JSON, not a pickle.** Loading a pickle can run code. JSON cannot, and the server does not need scikit-learn. The price is about 100 lines of our own scoring code. `train.py` stops if its answers differ from scikit-learn's.

**Links are never opened.** Opening one could tell the scammer that the address is active, or make our server attack somebody. We only read the address. The price: we cannot see where a short link goes, and we say so.

**HTTPS adds no trust.** Anybody can get a certificate for free. It means the connection is private, not that the owner is honest.

**Highlights count Unicode characters.** Python counts an emoji as one, JavaScript as two. The frontend uses `Array.from`, otherwise every mark after an emoji would shift.

## Backend

**SQLite locally, PostgreSQL in production.** SQLite needs no installation. The risk is that the two behave differently, for example with time zones, so CI runs every test on PostgreSQL. SQLite uses write-ahead logging because many users at once had to wait for the file.

**`analyses` has no message column.** What is not stored cannot leak.

**Statistics may fail, answers may not.** If the database is down, the user still gets the result.

**Rate limits live in memory.** The free plan runs one process, so Redis would add nothing. With more processes this must change.

**Admin login: server-side sessions, not JWT.** Logging out really ends the session. The database stores only a hash of the token. Passwords use Argon2id with 19 MiB, because the server has 512 MB.

**Admin calls go through the website's own address** (`/backend/admin` in `next.config.ts`). The two hosts are on different domains, and browsers block or limit third-party cookies. This way the cookie is first-party and `SameSite=Strict` works. Public calls go straight to the API.

**Additions to the plan:** a table `admin_sessions` and an endpoint `GET /admin/me`, so the page knows if someone is logged in.

## Hosting (limits checked 25 December 2026)

| Service | Used for | Free limits that matter |
|---|---|---|
| [Render](https://render.com/docs/free) | API | 512 MB memory, 0.1 CPU, sleeps after 15 minutes without visitors, about 1 minute to wake, 750 hours a month |
| [Neon](https://neon.com/docs/introduction/plans) | PostgreSQL | 1 GB per project, 100 compute hours a month, sleeps after 5 minutes |
| Vercel | Website | Free plan for personal, non-commercial projects. The proxy waits up to [120 seconds](https://vercel.com/changelog/cdn-origin-timeout-increased-to-two-minutes) |

Render's own free PostgreSQL was **not** chosen because it is deleted after 30 days. The website wakes the server as soon as the page opens and tells the user when it is still starting.

## Frontend

**Language switch in the browser, not in the address.** Simple, and pages stay static. The price: search engines see only the English version.

**One font for both scripts (Mukta), navy with a marker yellow.** The yellow is the idea of the product: we mark the words that matter. The risk levels also use an icon and words, never colour alone.

**Text size limit 5,000 characters.** Longer than any SMS. It keeps every analysis fast.

## Not done, on purpose

- A transformer model: not enough free disk space here, and it would not fit in 512 MB next to the API.
- The trained link and job models: they had learnt shortcuts.
- Looking up domain age: it needs an outside service and would send the user's link to it.
