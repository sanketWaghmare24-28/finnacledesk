# Execution Plan: Module 4

## Files to change
Only one file changes in this module:
- `claim_rules.py`: fill in the `decide_claim()` function body

## Files that stay as given
These files are already correct and complete; we use them as they are:
- `tests/test_module4.py` (locked, do not change)
- `claim_decision.py` (calls our function)
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` (the receipt flow)
- `data/rule_card.csv`, `data/employees.csv` (the rules and employee grades)

## What we will build

### Step 1: Parse the expense date
Convert `claim["expense_date"]` (a YYYY-MM-DD string) to a `datetime.date` object for comparison. The `today` argument is already a `datetime.date`, so we can subtract them.

### Step 2: Build the duplicate set
Create a set of `(normalized_vendor, date)` tuples from `earlier_claims`. Normalize each vendor to uppercase and collapse multiple spaces to one, stripping ends. Parse each `expense_date` string to a `datetime.date`. This set is built once at the start, so each duplicate check is one fast lookup.

### Step 3: Check FIN-001 meal limit
Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade is not in the dict (empty string or unknown grade), we cannot confirm the limit, so this check fails. If found, pass if `claim["amount"] <= limit`, fail otherwise. Record the check with what was compared (amount vs limit for the grade).

### Step 4: Check FIN-003 deadline
Calculate `(today - expense_date).days`. Pass if the age is at most `rules["max_age_days"]` (30), fail otherwise. Record the check with what was compared (the age in days vs the max).

### Step 5: Check FIN-008 duplicate
Normalize `claim["vendor"]` the same way as the set. Check if `(normalized_vendor, expense_date)` is in the duplicate set. Pass if not found, fail if found. Record the check with what was compared (vendor and date).

### Step 6: Decide the outcome
- If FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- Else if FIN-003 failed (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- Else if FIN-001 failed (over limit or no limit): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- Else all three passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

This order ensures duplicate wins over deadline (GR3), and that anything not clearly fine goes to manager review (GR2).

## Tests we will run

1. `uv run pytest tests/test_module4.py` — the locked tests for `decide_claim()`
2. `uv run pytest` — all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — end-to-end: should give "Approved automatically (AUTO-001)"
4. `uv run check.py` — ruff linter on every line

## What we will not do

- We will not change `tests/test_module4.py` (it is locked).
- We will not add extra features such as logging, caching, or additional rules beyond the three given.
- We will not read the rule card or employees file inside `decide_claim()` (the caller `claim_decision.py` does that and passes the rules dict).
- We will not add type hints beyond what is already in the function signature (the course uses Python 3.12+ syntax, which is already there).

If an extra feature would be useful (such as a reason field for manager review, or a helper function for vendor normalization), I will suggest it at Finish in one line, not build it now.
