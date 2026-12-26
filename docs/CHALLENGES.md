# Real problems and what they taught

## 1. Genuine bank messages looked like scams
**Symptom:** the first look at the test set showed 26.9% false alarms on bank messages from one project.
**Cause:** the model had seen thousands of scams that copy bank messages, and few real ones with "Not you? Call…".
**Fix:** six more sources of real bank formats, split before reading them; a limit on bank false alarms during tuning; and the model may not warn alone when a message asks for nothing.
**Result:** 1 in 167, and 0 in the 82 from unseen projects.
**Lesson:** an average hides the group that matters most. Measure that group separately.

## 2. Similar messages in training and test
**Symptom:** one chain of 1,559 similar messages landed in the test set.
**Cause:** message A resembles B, B resembles C, and so on, until unrelated messages are one group.
**Fix:** a stricter similarity limit (0.6 to 0.7), and groups of more than 100 go to training.
**Lesson:** look at the largest groups before trusting a split.

## 3. Wrong labels in public data
**Symptom:** the model learnt that receipts are scams.
**Cause:** people had forwarded ordinary receipts to the scam collection.
**Fix:** 363 such rows were removed from training and validation. The test labels stayed, although that lowers our score.
**Lesson:** read the data. Never "correct" the test set in your own favour.

## 4. "Never share your OTP" was flagged
**Symptom:** honest advice looked like a request for a code, above all in Hindi, where "not" comes at the end.
**Fix:** `is_negated()` looks before, inside and after the match, within one sentence.
**Lesson:** matching words is easy. Knowing whether they are asked for or warned against is the work.

## 5. Python's `\b` and Hindi
**Symptom:** some Hindi patterns matched half a word.
**Cause:** `\b` does not count Hindi vowel signs as letters.
**Fix:** `compile_pattern()` writes its own word end for Hindi.

## 6. Slow patterns
**Symptom:** long hostile texts made some patterns very slow.
**Cause:** open-ended gaps, so the work grew with the square of the length.
**Fix:** every gap has a limit, and tests measure the time.

## 7. A broken highlight, found only by CI
**Symptom:** the browser test expected "KYC has expired" to be marked, but found "KYC " and the rest in pieces.
**Cause:** after the model was added, its mark overlapped the rule's mark and cut it.
**Fix:** `_without_double_highlight()` in `pipeline.py`.
**Lesson:** the old browser test caught it. It had not been run again locally after the model was added.

## 8. A bank address that was for sale
**Symptom:** none. It was found while opening every address in our list of official sites.
**Cause:** `kotakbank.com` was on the list from memory, and now says "This website is for sale".
**Fix:** removed, with 12 others that could not be confirmed, and a test was added.
**Lesson:** a list of trusted names is security code. Check it, and check it again later.

## 9. Times were shown 5½ hours early
**Symptom:** the admin page showed 7:40 for feedback sent at 13:10.
**Cause:** SQLite forgets the time zone, so the browser took UTC for local time. PostgreSQL would have hidden the bug in CI.
**Fix:** the column type `UtcDateTime` in `db/models.py`, and a test.
**Lesson:** look at the finished page. All tests had passed.

## 10. Lost statistics under load
**Symptom:** with 20 users at once, the slowest 5% waited 3.2 seconds, and some rows were lost with "OperationalError".
**Cause:** SQLite lets one writer in at a time and locks the readers out.
**Fix:** write-ahead logging. The slowest 5% now take 1.0 second or more, and no row is lost. Production uses PostgreSQL.

## 11. A link model that was too good
**Symptom:** a trained link model caught 88% of phishing links.
**Cause:** removing "www." raised its false alarms from 7% to 26%. It had learnt how the lists were collected.
**Fix:** not shipped. The link checks are written rules.

## 12. The computer
Little free disk space ruled out a transformer. OneDrive made installs slow, because it syncs every small file. Keeping such projects outside OneDrive is better.

## 13. "Or else" was read as "not"
**Symptom:** "Apna OTP batao, nahi to account band ho jayega" (tell us your OTP or your account will be closed) did not trigger the OTP rule.
**Cause:** "nahi" means "not", but "nahi to" means "or else". The check for "do not share" believed the message was a warning. In the same way, the "not" in "could not be delivered, share your OTP" silenced the rule.
**Fix:** `rules.py` skips "nahi to", "नहीं तो" and "not delivered". It was found by writing test messages the way scammers write, while adding the call forwarding rule.
**Result:** 14 of 23 Hindi scams caught instead of 12, with no new false alarm.
**Lesson:** a safety exception can hide the exact thing you are looking for. Test the exceptions too.
