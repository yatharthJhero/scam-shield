# Interview preparation

Say things in your own words. If you cannot explain a part without this page, say "I am still learning that part". Interviewers respect it, and they notice when someone recites.

## The project in 30 seconds

> Scam Shield explains suspicious messages. You paste an SMS, a link or a QR code, and it marks the exact words that are warning signs and tells you what to do, in English or Hindi. Behind it are about 50 hand-written rules and a small text model that I compared on the same frozen test set. It is built with Next.js and FastAPI. It never says a message is safe, because no tool can know that.

## In 2 minutes

> People in India get messages such as "your KYC has expired" or "pay a fee to get the job". Many tools only give a score. I wanted to show the reason.
>
> The browser reads QR codes and screenshots itself, so pictures are never uploaded. The text goes to a FastAPI service. An engine cleans the text, finds links and UPI details, runs the rules and a TF-IDF model with logistic regression, and adds up points. Every reason on the screen is a sign that really changed the score.
>
> The most interesting part was evaluation. The model alone had the best F1, 0.89, but on validation data it flagged about 5% of genuine bank messages. For this product that is the worst mistake. Rules plus model flagged none of them there, so I chose that, although its F1 is 0.84. On the test set it flags 73% of scams and wrongly flags 2.4% of genuine messages. Hindi is the weakest part, because there is little real data.
>
> Messages are never stored unless the user agrees, and links are never opened.

## In 10 minutes

1. **Problem and users** (1 min): students, parents, shopkeepers. Principles: explain, stay calm, never say "safe".
2. **Demo** (2 min): see the script below.
3. **Architecture** (2 min): draw the picture from [ARCHITECTURE.md](ARCHITECTURE.md). Follow one message through it.
4. **Engine** (2 min): points, caps, supporting signs, negation. Show "Share your OTP" and "Never share your OTP".
5. **Machine learning** (2 min): grouping similar messages, frozen test set, the comparison table, the bank false alarms, the link model you did not ship.
6. **Limits and next steps** (1 min): Hindi data, scams that happen only on the phone, a fresh test set.

## Demo script, 2 minutes

| Time | Do | Say |
|---|---|---|
| 0:00 | Open the site | "My parents get messages like this." |
| 0:10 | Press the sample "KYC expired" | "High risk. First it says what to do, then why." |
| 0:35 | Point at number 1 in the message | "The address contains SBI's name but does not belong to SBI." |
| 0:50 | Paste "123456 is your OTP. Do not share it with anyone." | "The same words as a scam, but it is advice. No warning." |
| 1:10 | Upload a UPI QR code | "It shows who would be paid. Scanning sends money, it never receives it." |
| 1:30 | Switch to Hindi | "The same result for my parents." |
| 1:40 | Open "Lost money?" | "And this is for somebody who has already paid." |
| 1:50 | Open "How it works" | "Here is how often it is wrong." |

Open the site two minutes before, because the free server sleeps.

## Questions and answers

### The project

**1. Why this project?** Say your own true reason.
**2. Who uses it?** Nobody yet besides testing. It has no measured users, and I do not claim any.
**3. How is it different from asking a chatbot?** The same input always gives the same answer, each reason points to words, it costs nothing to run, and I can measure its mistakes.
**4. Why does it never say "safe"?** It sees only the text. A new scam can look perfect. A wrong "safe" does the most harm.
**5. What was hardest?** Genuine bank messages that look like scams. The first look at the test set showed 26.9% false alarms on one bank source. I added more real formats, a separate limit for bank messages, and the rule that the model cannot warn alone if a message asks for nothing.
**6. What would you do with another month?** Collect real Hindi messages with permission, improve the weak Hindi results with them, and make a fresh test set.
**7. Did you use AI tools?** Yes. See "Honest answers" below.

### Rules and engine

**8. Why rules when you have a model?** They explain themselves, they cover Indian scams that are missing in public data, and they alone can reach High risk.
**9. Why a model when you have rules?** The rules alone caught only 12% of the test scams. They recognise only what someone wrote down.
**10. Why is 12% so low?** The rules target Indian scams and were made strict. Most test scams are from other countries, and their links were removed by the authors. It is still a weak number.
**11. How is the score calculated?** Points per sign, a maximum per group, then the sum. 25 is Suspicious, 55 is High. Some signs, like asking for an OTP, are High alone.
**12. Why maximums per group?** Three ways to say "urgent" are still one idea.
**13. Where do the points come from?** Judgement, then checked with examples. They are not learnt. Learning them would need much more labelled Indian data. *Follow-up: is that a weakness?* Yes. The two numbers that connect the model were tuned on validation data; the rule points were not.
**14. How do you handle "never share your OTP"?** `is_negated()` looks for "never", "do not", "mat", "न" before, inside and after the match, in the same sentence. "Do not ignore" does not count.
**15. Can a scammer avoid the rules?** Yes. Look-alike letters and spaces are undone by `normalise()`, but new wording can pass. The code is public too. That is why the result is never "safe".
**16. How do you highlight the original text after changing it?** `normalise()` keeps the original position of every letter.
**17. How do you detect Hinglish?** Hindi letters mean Hindi. Latin letters with common Hindi words mean Hinglish. It is simple and can be wrong on short texts.
**18. How do you check a link without opening it?** I look at the name: a known brand on a domain that is not theirs, number addresses, short links, unusual letters. Opening it could tell the scammer that somebody is there, or let people misuse my server.
**19. What does HTTPS prove?** Only that the connection is private. Scammers have certificates too.
**20. How did you make sure official addresses are right?** I requested each one. 13 were removed. One old bank address was for sale.
**21. What is a UPI QR code?** A text such as `upi://pay?pa=name@bank&pn=Name&am=500`. The name is typed by whoever made the code, so it proves nothing.

### Machine learning

**22. Explain TF-IDF.** Words get a high number when they are frequent in this message and rare in others.
**23. Explain logistic regression.** A weighted sum of the features, squeezed to a number between 0 and 1.
**24. Why not a transformer or BERT?** I did not try one: my computer lacked the disk space, and the free server has 512 MB. It might do better, above all for Hindi. I cannot say, because I did not measure it.
**25. Why not an LLM API?** It costs money, sends private messages to another company, and can answer differently each time.
**26. Why pieces of words as features?** Spelling varies: "bhejo", "bhejiye", "bhej do". *Follow-up: did they help?* On English validation data hardly: words alone reached a PR-AUC of 0.9937, both together 0.9935. I kept them for spelling variants in Hinglish.
**27. How did you split the data?** Similar messages are grouped first, and a group stays on one side. Then the test set was frozen with fingerprints.
**28. What is data leakage?** Information from the test reaches training. Here: copied scams with small changes.
**29. Precision or recall, which matters more?** For bank messages false alarms, because users stop trusting real alerts. But a missed scam can cost money, so the text never says "safe".
**30. Why not accuracy?** It hides the errors when one group is larger.
**31. What is PR-AUC?** Precision against recall over all limits. It fits data where the scam group matters most.
**32. Your model alone has a better F1. Why not ship it?** On validation it flagged 4.9% of genuine bank messages, the combination none. I made the choice on validation, not on the test set.
**33. On the test set the model alone also has fewer false alarms: 1.5% against 2.4%. So was it the wrong choice?** In total yes, 14 wrong warnings against 23. But look at which ones: on genuine bank messages the model alone was wrong 6 times and the combination once. The combination's extra mistakes are in messages people had reported as suspicious (14 against 5) and in the Hindi set (7 against 3). Changing the choice after seeing the test would also be cheating.
**34. How did you choose the threshold?** The best F1 on validation with at most 1.5% false alarms, 2% on bank messages and 5% on Hindi.
**35. How often did you look at the test set?** Three times. All three are saved. After the first look I changed the data and the rules, so the final numbers are slightly optimistic.
**36. What is a confidence interval here?** I drew the test set again 500 times with replacement. F1 was between 0.816 and 0.856 in 95% of them. It covers luck in the sample, not a change in scams.
**37. How do you know it learnt no shortcuts?** I added links to genuine messages, removed links from scams, and left out a whole source. It leans on links somewhat: false alarms rise from 1.45% to 5.8%.
**38. Which model did you not ship?** The link model. It caught 88%, but removing "www." raised false alarms from 7% to 26%.
**39. How did you use synthetic data?** Only for training, marked by source, never in a headline number. It cut false alarms in Hindi from 36% to 6%, but also lowered recall from 55% to 30%, for the model alone.
**40. How good is Hindi?** Weak: 14 of 23 scams caught, 6 of 28 genuine messages flagged. The samples are too small for firm numbers.
**41. How do you treat class imbalance?** `class_weight="balanced"`, and metrics other than accuracy. *Follow-up: real life?* Most real messages are genuine, so real precision would be lower than in my test.
**42. Is the probability calibrated?** Not checked. I use it to give points, and I do not show it to users.
**43. Why not pickle?** Loading a pickle can run code. I export the numbers to JSON and use about 100 lines of Python. Training stops if the result differs from scikit-learn.
**44. How would you notice that the model gets old?** Feedback on wrong results and the share of warnings by day. A real system would label a new sample every month.
**45. Were the labels correct?** Not all. Of 50 random misses, about 21 looked like receipts to me. I removed such rows from training and left the test set alone.

### Backend and database

**46. Why FastAPI?** Checked inputs from type hints and automatic documentation. The engine and training are Python too.
**47. Why not Django?** It brings a lot I do not need. Its ready-made admin page would have been a real advantage.
**48. Why PostgreSQL and SQLite?** PostgreSQL in production, SQLite for easy local work. CI tests on PostgreSQL. SQLite still had its own bug with time zones.
**49. What is in the database?** Level, type, language, rule names, versions and time. No message, unless the user shares it.
**50. What if the database is down?** The user still gets the answer. Only the statistics are lost.
**51. What is a migration?** A recorded change to the tables. CI applies them, undoes them and applies them again.
**52. How does the rate limit work?** It keeps the times of the last minute for each address in memory. *Follow-up: with five servers?* It would need a shared store such as Redis.
**53. How many users can it serve?** On my laptop about 40 requests a second with SQLite, and no errors at 20 users at once. The free server is much weaker and is not measured.

### Security

**54. How does the admin login work?** An Argon2id password hash, a random token in an HttpOnly cookie, and only a hash of the token in the database.
**55. Why not JWT?** Logging out should end the session at once. With JWT that needs a list of cancelled tokens, which is a session table again.
**56. What is CSRF?** Another website makes your browser send a request with your cookie. I use SameSite=Strict, an Origin check and a token.
**57. What is XSS?** Someone else's script runs in your page. React escapes text and I never insert raw HTML. A content policy adds a second wall.
**58. How do you log in when website and API have different domains?** Admin calls go through a Next.js rewrite, so the cookie belongs to the website.
**59. What is ReDoS?** A pattern that takes extremely long on a special text. I limit the text and every gap, and test with hostile input.
**60. Is redaction perfect?** No. It finds phones, e-mails and account numbers, but can miss names. The user is told before sharing.

### Frontend and testing

**61. Why Next.js?** Static pages, simple hosting, and the rewrite for admin cookies. Plain React would also have worked.
**62. How do you handle the sleeping server?** The page calls `/health` when it opens. After 4 seconds of waiting it explains the delay.
**63. How do you avoid old answers replacing new ones?** Every request has a number. Only the latest may change the page.
**64. How did you make it accessible?** Levels have words and icons, not only colour. All pages are checked with axe in both languages, and one test uses only the keyboard. *Follow-up: is that enough?* No. axe finds only part of the problems, and nobody with a screen reader has tested it.
**65. What do your tests cover?** The engine by example, the API, the frontend logic, and full use in a browser at two screen sizes. *Follow-up: a bug they missed?* The admin page showed times 5½ hours early. I saw it on a screenshot and then wrote a test.
**66. What does CI do?** Checks style, types, tests on PostgreSQL, migrations, the build, browser tests and known unsafe packages, on every push.

## The hardest real problems

Learn three of them well from [CHALLENGES.md](CHALLENGES.md): number 1 (bank messages), number 4 (negation) and number 11 (the link model). For each: what you saw, why it happened, what changed, what you learnt.

## Honest answers

**"Did you write this yourself?"**
> I built it with an AI coding assistant, which wrote most of the first version of the code and documents. I set the goal, the rules it had to follow and the limits. Since then I have worked through [name the parts you really studied] and changed [name your own change]. I can explain those in detail.

Say only what is true on that day. Do not claim users, accuracy above the measured numbers, or parts you have not studied.

**Before you call a part your own work, you should be able to:**

| Part | Prove it to yourself by |
|---|---|
| Engine | doing exercise 3 without the solution |
| Machine learning | explaining the comparison table and the four looks at the test set, and doing exercises 1 and 4 |
| API and database | doing exercise 5 and explaining a migration |
| Frontend | doing exercise 2 and explaining `useCheck.ts` line by line |
| Security | explaining login, cookie and CSRF token with a drawing |
| Deployment | putting it online yourself with [NEEDS_ME.md](NEEDS_ME.md) |

## Lines for your CV

Use only what you can explain. Mention AI assistance if you are asked.

- Built Scam Shield, a bilingual (English and Hindi) web app that explains warning signs in messages, links and UPI QR codes, with Next.js, TypeScript, FastAPI and PostgreSQL.
- Combined about 50 explainable rules with a TF-IDF and logistic regression model: 97.8% precision and 73.4% recall on a frozen test set of 2,353 messages, with 1 false alarm in 167 genuine Indian bank message formats.
- Compared four approaches on one test set and rejected a link model after a test showed it had learnt a shortcut.
- Automated tests on PostgreSQL and in a real browser, including accessibility checks, with GitHub Actions.

Do not write "deployed" until it is online.
