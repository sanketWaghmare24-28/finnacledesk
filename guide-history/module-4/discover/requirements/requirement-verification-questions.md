# Requirements Verification Questions: Module 4

## Question 1: Grade with no meal limit
When an employee's grade is empty or not in the meal limit table (for example, grade 4 or grade ""), should the function:
- **A. Send to manager_review (recommended)** — the safe default when we can't confirm the limit
- B. Refuse the claim with decided_by "FIN-001"
- C. Approve with a warning
- D. Other (please describe)

**Why recommended:** Anything not clearly fine goes to manager_review. An unknown grade means we don't know the limit, so we can't approve.

[Answer]: A

---

## Question 2: Vendor matching for duplicates
When comparing vendor names, should the function:
- **A. Normalize to uppercase, strip extra spaces inside and at ends (recommended)** — matches "Cafe  Aroma ", "CAFE AROMA", "cafe aroma"
- B. Only strip spaces at the ends, keep case-sensitive
- C. Exact match only
- D. Other (please describe)

**Why recommended:** The docstring says "ignoring capitals and extra spaces" and gives the example "Cafe  Aroma" matching "CAFE AROMA".

[Answer]: A

---

## Question 3: Date comparison for FIN-003
The docstring says "30 days passes, 31 fails". With today = 2026-12-09:
- **A. expense_date must be >= 2026-11-09 (recommended)** — the claim is at most 30 days old (day 0 to day 30, inclusive)
- B. expense_date must be > 2026-11-09 — the claim is strictly less than 31 days old
- C. Other (please describe)

**Why recommended:** The test `test_thirty_days_old_passes` expects expense_date "2026-11-09" to pass with today = 2026-12-09, which is exactly 30 days. The test `test_thirty_one_days_old_is_refused_by_fin_003` expects "2026-11-08" (31 days) to fail.

[Answer]: A

---

## Question 4: Order of checks for the duplicate vs deadline conflict
If a claim is both a duplicate and past the deadline, the function should:
- **A. Refuse with decided_by "FIN-008" (duplicate wins, recommended)** — the test `test_a_duplicate_wins_over_the_deadline` requires this
- B. Refuse with decided_by "FIN-003" (deadline wins)
- C. Refuse with decided_by showing both rules
- D. Other (please describe)

**Why recommended:** The test file explicitly checks that duplicate wins over deadline.

[Answer]: A

---

## Question 5: The "checked" field format
Each check dictionary has a "checked" field showing what was compared. Should it:
- **A. Be a plain English sentence (recommended)** — readable, matches how `claim_decision.py` writes its checks
- B. Be structured data like JSON
- C. Be a short code
- D. Other (please describe)

**Why recommended:** `claim_decision.py` writes checks like `"checked": "category read from the receipt: meal"`, and the test only requires that `check["checked"]` is truthy (not empty).

[Answer]: A

---

## Assumptions

1. **Date format in claim**: The `expense_date` field in the claim dict is a string in YYYY-MM-DD format, which we parse to `datetime.date` for comparison.

2. **Date format in earlier_claims**: Each dict in `earlier_claims` also has `expense_date` as a YYYY-MM-DD string, which we parse for the duplicate set.

3. **Vendor normalization is enough**: We don't need to handle typos or abbreviations (e.g., "Starbucks" vs "Starbucks Coffee"), only capitals and extra spaces.

4. **All three checks run every time**: Even if FIN-001 fails, we still run FIN-003 and FIN-008 and return all three in the checks list, so the manager or audit log can see what happened.

5. **Empty grade is treated as unknown**: An empty string for grade means we have no limit to check against, so it goes to manager_review.
