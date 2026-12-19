# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Remove the `raise NotImplementedError` line from `decide_claim()`

- [x] **Step 2:** Parse `claim["expense_date"]` to a `datetime.date` object using `date.fromisoformat()`

- [x] **Step 3:** Build a set of `(normalized_vendor, date)` tuples from `earlier_claims`
  - Create a helper: `normalized = " ".join(vendor.split()).upper()` (collapses spaces, strips ends, uppercases)
  - For each claim in `earlier_claims`, parse its `expense_date` and add `(normalized_vendor, date)` to the set

- [x] **Step 4:** Check FIN-001 meal limit
  - Get the grade from `claim["grade"]`
  - Look it up in `rules["meal_limit"]`
  - If grade not in the dict, the check fails (we cannot confirm the limit)
  - If found, pass if `claim["amount"] <= limit`, fail otherwise
  - Build the check dict: `{"rule_id": "FIN-001", "name": "Meal expense within limit for grade", "checked": "₹<amount> for grade <grade> (limit ₹<limit> or unknown)", "passed": <bool>}`

- [x] **Step 5:** Check FIN-003 deadline
  - Calculate `age_days = (today - expense_date).days`
  - Pass if `age_days <= rules["max_age_days"]`, fail otherwise
  - Build the check dict: `{"rule_id": "FIN-003", "name": "Expense within deadline", "checked": "<age_days> days old (max <max_age_days>)", "passed": <bool>}`

- [x] **Step 6:** Check FIN-008 duplicate
  - Normalize `claim["vendor"]` the same way as the set
  - Check if `(normalized_vendor, expense_date)` is in the duplicate set
  - Pass if not in set, fail if in set
  - Build the check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate claim", "checked": "Vendor '<vendor>' on <date> <is/is not> in earlier claims", "passed": <bool>}`

- [x] **Step 7:** Decide the outcome based on which checks failed
  - If `not check_duplicate["passed"]`: return `{"decision": "refused", "decided_by": "FIN-008", "checks": [check_meal, check_deadline, check_duplicate]}`
  - Elif `not check_deadline["passed"]`: return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
  - Elif `not check_meal["passed"]`: return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
  - Else: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

- [x] **Step 8:** Run `uv run pytest tests/test_module4.py` and verify all tests pass

- [x] **Step 9:** Run `uv run pytest` and verify all tests (including earlier modules) pass

- [x] **Step 10:** Run the end-to-end test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, verify "Approved automatically (AUTO-001)"

- [x] **Step 11:** Run `uv run check.py` and verify every line passes
