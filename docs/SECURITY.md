# Security and privacy

## What we protect

1. The message a worried person pastes. It may hold names, account numbers and codes.
2. The admin account and shared feedback.
3. The service itself, on a very small server.

## Threats and answers

| Threat | Answer | Where |
|---|---|---|
| Messages leak from the database | They are never stored. The table has no column for them | `db/models.py` |
| Messages leak through logs or error reports | No request bodies in logs, access log off, database errors hide values, validation errors do not repeat the input | `core/errors.py`, `db/session.py`, `render.yaml` |
| Shared feedback has personal details | Needs consent. Phones, e-mails, UPI IDs, PAN, IFSC, long numbers and greeted names are removed. The user sees what was saved | `core/redact.py` |
| Our server is used to visit a dangerous link (SSRF) | Links are never opened. A test blocks the network and runs the engine | `tests/test_extract.py` |
| A script hidden in a message runs in the page (XSS) | React escapes all text; no raw HTML is used; Content-Security-Policy | `HighlightedMessage.tsx`, `next.config.ts` |
| A crafted text makes a pattern run for minutes (ReDoS) | 5,000 character limit, limited gaps in patterns, speed tests on hostile text | `rules.py`, `tests` |
| Too many requests | Limits per address and in total, 32 KB body limit | `core/rate_limit.py`, `core/middleware.py` |
| Faked `X-Forwarded-For` avoids the limit | Only the entries added by our own proxies are believed | `client_ip()` |
| Password guessing | Argon2id, 5 tries a minute per address and 20 in total, same answer for unknown users | `core/security.py` |
| Another website acts as the admin (CSRF) | `SameSite=Strict` cookie, Origin check and a CSRF token | `api/admin.py` |
| Stolen session | `HttpOnly` and `Secure` cookie, ends after 8 hours, logging out deletes it on the server, only a hash is stored | `db/repository.py` |
| The model file runs code when loaded | It is JSON, not a pickle | `engine/model.py` |
| Unsafe packages | `pip-audit` and `npm audit` run in CI | `ci.yml` |
| Secrets in Git | Only `.env.example` is committed | `.gitignore` |

## Checked on 25 December 2026

- `pip-audit`: no known vulnerabilities. `npm audit`: 0 vulnerabilities.
- The browser test logs in, checks the cookie flags, logs out and shows that the old cookie no longer works.
- Found and fixed in the review: the admin proxy forwarded every API path, logins had no total limit, and `/stats` had no limit.

## Known limits

- Redaction **cannot find every name or address**. The website says so before sharing.
- The total login limit means an attacker could keep the real admin out for as long as the attack lasts. For a review page that is better than a frozen server.
- Limits are kept in memory. They restart with the server and work for one process only.
- The policy allows inline scripts, because static Next.js pages need them.
- `TRUSTED_PROXY_HOPS` must be checked on the real host ([NEEDS_ME.md](NEEDS_ME.md)). If it is too high, limits can be avoided. If it is 0 there, everybody shares one limit.
- No outside expert has tested this.
