# Sources for facts shown to users

Every India-specific fact in the website comes from this list. Checked on **25 December 2026**. Recheck before relying on it after a few months, and always when a rule has a start date.

"Read" means the page itself was opened. "Search" means only a search engine's summary of the official page was seen, because the site refused automated access. Open those yourself once (see [NEEDS_ME.md](NEEDS_ME.md)).

| Fact used | Where it appears | Source | How checked |
|---|---|---|---|
| 1930 is the toll-free cyber crime helpline | Help now, next steps | [PIB 2110809](https://pib.gov.in/PressReleasePage.aspx?PRID=2110809), [PIB 2290377](https://pib.gov.in/PressReleasePage.aspx?PRID=2290377) | Read |
| Complaints can be filed at cybercrime.gov.in | Help now | [cybercrime.gov.in](https://cybercrime.gov.in/) and the PIB pages above | Read |
| Suspicious calls and messages can be reported on Sanchar Saathi (Chakshu) within 30 days. It is not for lost money | Help now | [sancharsaathi.gov.in/sfc](https://sancharsaathi.gov.in/sfc/) | Read |
| From 1 January 2027: no loss for the customer when a third party is at fault and the bank is told within 5 calendar days; the bank bears losses after the report; a once-in-a-lifetime partial payment for some victims with losses up to ₹50,000 | Help now, "What your bank must do" | [RBI/2026-27/167, 24 June 2026](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13543) (commercial banks) | Read |
| Other kinds of banks have similar rules | Reason the page says "ask your bank" | RBI notifications 13544, 13545, 13548, 13549 | Search |
| A UPI PIN or a QR scan is for paying, never for receiving | Rules, Learn, UPI details | [RBI BE(A)WARE booklet](https://www.rbi.org.in/commonman/Upload/english/Content/PDFs/English%20BEAWARE.pdf), [RBI Kehta Hai](https://rbikehtahai.rbi.org.in/qr.html), [NPCI](https://www.npci.org.in/fraud-awareness) | Search |
| "Digital arrest" does not exist in law, and agencies do not investigate by phone or video call | Learn, Help now, rule text | [PM's address, 27 October 2024 (PIB 2068606)](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2068606), [PIB 2020570](https://pib.gov.in/PressReleasePage.aspx?PRID=2020570) | Search (first), read (second) |
| Scammers ask people to dial codes starting with \*21\*, \*61\* or \*67\*, which forward their calls; `##002#` cancels all call forwarding | Rule text, next steps, Learn, Help now | I4C (Ministry of Home Affairs) advisory TAU/ADV/007, 4 December 2025, [copy published by OneIndia](https://www.oneindia.com/downloads/2025/12/ussd-01.pdf) | Read (the copy; no official page with it was found) |
| \*401\* followed by a number also forwards calls, and telecom companies never ask people to dial it | Rule text, Learn | Department of Telecommunications warning, January 2024, [as reported by The Tribune](https://www.tribuneindia.com/news/india/malicious-calls-centre-warns-users-against-dialling-401-followed-by-unknown-mobile-number-580387) | Search |
| Banks were told to move to addresses ending in .bank.in | Link check, Learn | [RBI/2025-26/28, 22 April 2025](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12837) | Read |

## Official website addresses

`backend/app/engine/brands.py` lists the real addresses of banks and companies. Each was requested over HTTPS on 25 December 2026. 13 addresses were removed because they did not answer or could not be confirmed. One of them, `kotakbank.com`, showed "This website is for sale", so anybody could have bought it. Some remaining sites answer "403" to scripts, which proves only that the address is in use.

## Left out because it could not be confirmed

- Whether operators still have call forwarding by code switched off, as the Department of Telecommunications ordered from 15 April 2024. The later I4C advisory says the scam still works, so we warn either way
- Whether UPI "collect requests" between people have been switched off
- SEBI's exact advice text (we only tell users to look at SEBI's own website)

## General safety advice

Steps such as "switch on flight mode", "uninstall the app", "call the old number" and "lock your Aadhaar biometrics" are common-sense advice, not quotations from an official page.
