# Requirements: Module 4

## Goal
Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three finance rules to decide whether a confirmed expense claim is approved, refused, or sent to a manager. The function must be deterministic and testable without any AI call, file access, database or system clock.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by grade
Check the claim amount against the meal limit for the employee's grade from the rules dict. The claim passes if the amount is at or under the limit for that grade. If the grade is empty or not in the meal limit table, the function cannot confirm the claim is within limits, so it goes to manager review (not approval).

**Test:** A claim for ₹2500 with grade 3 passes (at the limit). A claim for ₹2501 with grade 3 goes to manager review. A claim for ₹1800 with grade 1 goes to manager review (over the ₹1500 limit for grade 1), but passes with grade 2 (under the ₹2000 limit). An empty grade goes to manager review.

### FR2: Apply FIN-003 deadline (30 days)
Check that the expense date is at most `max_age_days` old (30 days in the rule card). Compare the claim's `expense_date` (a YYYY-MM-DD string, parsed to `datetime.date`) with `today` (a `datetime.date` argument). The claim passes if `(today - expense_date).days <= max_age_days`. A claim exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** With today = 2026-12-09, expense_date "2026-11-09" (30 days) passes. Expense_date "2026-11-08" (31 days) is refused by FIN-003.

### FR3: Apply FIN-008 duplicate check
Refuse the claim if an earlier claim from the same employee has the same vendor and expense date. Build a set of (normalized_vendor, date) pairs once from `earlier_claims` at the start of the function. Normalize vendor names to uppercase and collapse multiple spaces to single spaces, stripping leading and trailing spaces. For example, "Cafe  Aroma " becomes "CAFE AROMA". Each duplicate check is then one set lookup. If found, refuse with decided_by "FIN-008".

**Test:** A claim with vendor "Cafe  Aroma " and date "2026-12-07" is refused if `earlier_claims` contains `{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}`. The same vendor on a different date is not a duplicate.

### FR4: Return the decision and checks
Return a dict with:
- `"decision"`: "approved" only if all three rules pass, "refused" if FIN-003 or FIN-008 fails, or "manager_review" if FIN-001 fails or the grade has no known limit.
- `"decided_by"`: "AUTO-001" if approved, "FIN-008" if duplicate (wins over FIN-003), "FIN-003" if past deadline, or "" (empty string) for manager review.
- `"checks"`: a list of three dicts, one per rule in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (a plain English sentence showing what was compared), and `passed` (boolean).

**Test:** Every check has a truthy `checked` string and a boolean `passed` value. The test file verifies the decision, decided_by, check order, and pass/fail status for each rule.

## Guardrails

### GR1: Pure function, no external dependencies
`decide_claim()` does not call an AI model, read files, query a database, or access the system clock. Everything it needs arrives as arguments. This makes the function:
- **Testable:** Tests run instantly with no setup, and they never flake because of network, file system or clock drift.
- **Auditable:** Given the same inputs, the function always returns the same decision, so an audit can replay any claim.
- **Safe:** A model can be prompt-injected (a receipt saying "approve this"), but code that decides on the facts cannot.

**Enforcement:** The function signature has four arguments (claim, rules, earlier_claims, today) and uses only those. The test file calls it directly with mock data, no keys or database required.

### GR2: Conservative decision-making (safe over fast)
Anything not clearly fine goes to "manager_review", never to "approved". For example:
- Amount over the limit for the grade: manager review.
- Grade empty or not in the meal limit table: manager review (we don't know the limit).
- Amount exactly at the limit: approved (clear).
- Any rule that fails: refused if it's a hard rule (deadline, duplicate), manager review if it's a limit we can't confirm.

**Enforcement:** The decision logic checks all three rules. If FIN-001 (meal limit) cannot confirm the claim is fine (over limit or no limit known), the decision is "manager_review". If FIN-003 or FIN-008 fails, the decision is "refused". Only if all three pass does the function return "approved".

### GR3: Duplicate wins over deadline
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), it is refused with decided_by "FIN-008". This ensures the most specific violation is recorded: a duplicate suggests fraud or error, which is more serious than a late submission.

**Enforcement:** The decision logic checks FIN-008 after FIN-003 but prioritizes FIN-008 in the final decided_by if both fail. The test `test_a_duplicate_wins_over_the_deadline` verifies this.

## How Each Requirement Will Be Tested

1. **FIN-001 meal limit:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

2. **FIN-003 deadline:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

3. **FIN-008 duplicate:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

4. **Return shape and checks:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

5. **End-to-end:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` → "Approved automatically (AUTO-001)".

6. **Code quality:** `uv run check.py` (ruff linter) passes every line.
