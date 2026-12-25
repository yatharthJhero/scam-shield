# Exercise solutions

Try first. The code for 3 and 5 was applied to the project, tested, and removed again.

## 1. Results by hand

| | Flagged | Not flagged |
|---|---|---|
| Scam | 1,017 | 371 |
| Genuine | 23 | 942 |

- Precision = 1017 / (1017 + 23) = **97.8%**
- Recall = 1017 / (1017 + 371) = **73.3%**
- F1 = 2 × 0.978 × 0.733 / (0.978 + 0.733) = **0.838**
- False positive rate = 23 / (23 + 942) = **2.4%**

## 2. The emoji

"is not shifted by emoji, which JavaScript counts as two units" fails. JavaScript stores 😀 as two units, so `split("")` gives two pieces. The API counts it as one character, so every mark after the emoji moves by one.

## 3. The call forwarding rule

```diff
diff --git a/backend/app/engine/rule_catalog.py b/backend/app/engine/rule_catalog.py
--- a/backend/app/engine/rule_catalog.py
+++ b/backend/app/engine/rule_catalog.py
@@ -98,6 +98,22 @@ TEXT_RULES: tuple[Rule, ...] = (
         # Drivers and delivery staff really do ask for a delivery OTP. Advice about fraudsters is not a request.
         unless=r"fraudster|report (?:scam|fraud|spam)|scammer|beware|savdhan|सावधान|धोखेबाज|(?:delivery|captain|driver|rider|ride|trip|pickup)(?!.*(?:cancel|refund|block|kyc))|customer care number",
     ),
+    Rule(
+        id="call_forwarding_code",
+        group="secret",
+        weight=40,
+        types=(T.OTHER,),
+        title=Bilingual("Asks you to dial a call forwarding code", "कॉल फ़ॉरवर्ड करने वाला कोड डायल करने को कहा गया है"),
+        explanation=Bilingual(
+            "Codes such as *401* send your calls to another number. The other person could then receive codes that are read out in a call.",
+            "*401* जैसे कोड आपकी कॉल किसी दूसरे नंबर पर भेज देते हैं। फिर कॉल पर बताए जाने वाले कोड सामने वाले को मिल सकते हैं।",
+        ),
+        patterns={
+            "english": (r"\b(?:dial|call|press|type)\b~\*(?:21|401)\*",),
+            "hinglish": (r"\*(?:21|401)\*~\b(?:dial|call|type) (?:karo|karein|kare|kijiye)\b",),
+            "hindi": (r"\*(?:21|401)\*~डायल",),
+        },
+    ),
     Rule(
         id="pin_to_receive",
         group="secret",
diff --git a/backend/tests/rule_cases.py b/backend/tests/rule_cases.py
--- a/backend/tests/rule_cases.py
+++ b/backend/tests/rule_cases.py
@@ -8,6 +8,10 @@ RULE_CASES: dict[str, tuple[list[str], list[str]]] = {
          "अपना ओटीपी किसी को न बताएं", "Bank never asks you to share your PIN", "Share OTP 4521 with the delivery agent to get your order",
          "Send me your address with pin code", "Share your OTP with nobody"],
     ),
+    "call_forwarding_code": (
+        ["Dial *401*9876543210# to activate your delivery", "Parcel ke liye *401*9876543210# dial karein", "अपने फ़ोन से *401*9876543210# डायल करें"],
+        ["Never dial *401* codes that a caller gives you", "Dial *123# to check your balance", "*401* dial mat karein"],
+    ),
     "pin_to_receive": (
         ["Scan it and enter your UPI PIN to receive the money.", "To receive Rs 5000 scan this QR code", "QR scan karo paise aa jayenge",
          "पैसे पाने के लिए अपना पिन डालें", "Accept the collect request to get your refund"],
```

`respects_negation` is on by default, so "never dial" stays quiet. The weight is 40, so the rule alone gives Suspicious; together with other signs it can become High. Before shipping it, find an official source for the codes and add it to `SOURCES.md`, then run `ml\run_all.py`.

## 4. Reading mistakes

There is no single answer. You will probably see three kinds: receipts that are not scams at all (wrong labels), messages whose dangerous part was the removed link, and real misses in calm, ordinary wording. Only the third kind can be fixed by a better model.

## 5. Checks by input type

```diff
diff --git a/backend/app/db/repository.py b/backend/app/db/repository.py
--- a/backend/app/db/repository.py
+++ b/backend/app/db/repository.py
@@ -85,6 +85,7 @@ def stats(db: Session) -> dict[str, object]:
         "by_risk_level": _count_by(db, Analysis.risk_level),
         "by_scam_type": _count_by(db, Analysis.scam_type),
         "by_language": _count_by(db, Analysis.language),
+        "by_input_type": _count_by(db, Analysis.input_type),
         "feedback": _count_by(db, Feedback.verdict),
         "daily": [
             {"date": date, "total": sum(c.values()), "warned": c["high"] + c["suspicious"]}
diff --git a/backend/app/schemas/api.py b/backend/app/schemas/api.py
--- a/backend/app/schemas/api.py
+++ b/backend/app/schemas/api.py
@@ -141,6 +141,7 @@ class StatsResponse(BaseModel):
     by_risk_level: dict[str, int]
     by_scam_type: dict[str, int]
     by_language: dict[str, int]
+    by_input_type: dict[str, int]
     feedback: dict[str, int]
     daily: list[DailyCount]
 
diff --git a/backend/tests/test_api.py b/backend/tests/test_api.py
--- a/backend/tests/test_api.py
+++ b/backend/tests/test_api.py
@@ -207,6 +207,7 @@ def test_stats(client: TestClient) -> None:
     body = client.get(f"{V1}/stats").json()
     assert body["by_risk_level"] == {"high": 1, "no_strong_signs": 1}
     assert body["by_scam_type"] == {"bank_kyc": 1}
+    assert body["by_input_type"] == {"message": 2}
     assert [(d["total"], d["warned"]) for d in body["daily"]] == [(2, 1)]
 
 
```

The website ignores the new field until you add it to `frontend/src/lib/types.ts` and draw it in `InsightsView.tsx` with `Bars`.
