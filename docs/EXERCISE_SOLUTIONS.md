# Exercise solutions

Try first. The code for 5 was applied to the project, tested, and removed again. The answer to 3 is in the project.

## 1. Results by hand

| | Flagged | Not flagged |
|---|---|---|
| Scam | 1,019 | 369 |
| Genuine | 23 | 942 |

- Precision = 1019 / (1019 + 23) = **97.8%**
- Recall = 1019 / (1019 + 369) = **73.4%**
- F1 = 2 × 0.978 × 0.734 / (0.978 + 0.734) = **0.839**
- False positive rate = 23 / (23 + 942) = **2.4%**

## 2. The emoji

"is not shifted by emoji, which JavaScript counts as two units" fails. JavaScript stores 😀 as two units, so `split("")` gives two pieces. The API counts it as one character, so every mark after the emoji moves by one.

## 3. The call forwarding rule

Compare yours with `call_forwarding_code` in `rule_catalog.py`. Different patterns are fine if the tests pass.

With `respects_negation=True`, "Your parcel could not be delivered, dial \*21\*…" may stay quiet: the general check looks for words such as "not" anywhere earlier in the sentence and cannot tell what they belong to. So this rule switches it off and uses `unless` to look for "do not dial" itself.

The other traps are operators' own menus (`*21*100#`), honest help texts with a blank for the number (`*21*<number>#`), and "dial karo, **nahi to** parcel wapas jayega", where "nahi to" means "or else".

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
