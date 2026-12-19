"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse the expense date from YYYY-MM-DD string to datetime.date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build a set of (normalized_vendor, date) for duplicate checking
    # Normalize: collapse multiple spaces to one, strip ends, uppercase
    earlier_set = set()
    for ec in earlier_claims:
        normalized_vendor = " ".join(ec["vendor"].split()).upper()
        ec_date = date.fromisoformat(ec["expense_date"])
        earlier_set.add((normalized_vendor, ec_date))
    
    # Check FIN-001: meal limit by grade
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        meal_passed = amount <= limit
        meal_checked = f"₹{amount:,.2f} for grade {grade} (limit ₹{limit:,.2f})"
    else:
        # Grade unknown or not in the table: we can't confirm the limit
        meal_passed = False
        meal_checked = f"₹{amount:,.2f} for grade '{grade}' (no limit known)"
    
    check_meal = {
        "rule_id": "FIN-001",
        "name": "Meal expense within limit for grade",
        "checked": meal_checked,
        "passed": meal_passed
    }
    
    # Check FIN-003: deadline (max_age_days)
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    deadline_passed = age_days <= max_age_days
    
    check_deadline = {
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old (max {max_age_days})",
        "passed": deadline_passed
    }
    
    # Check FIN-008: duplicate (same vendor and date)
    normalized_claim_vendor = " ".join(claim["vendor"].split()).upper()
    is_duplicate = (normalized_claim_vendor, expense_date) in earlier_set
    duplicate_passed = not is_duplicate
    
    if is_duplicate:
        duplicate_checked = f"Vendor '{claim['vendor']}' on {expense_date} is in earlier claims"
    else:
        duplicate_checked = f"Vendor '{claim['vendor']}' on {expense_date} is not in earlier claims"
    
    check_duplicate = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": duplicate_checked,
        "passed": duplicate_passed
    }
    
    # Decide the outcome based on which checks failed
    # Priority: duplicate > deadline > meal limit (or unknown)
    checks = [check_meal, check_deadline, check_duplicate]
    
    if not duplicate_passed:
        # Duplicate: refuse with FIN-008 (wins over deadline per test)
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not deadline_passed:
        # Past deadline: refuse with FIN-003
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif not meal_passed:
        # Over limit or no limit known: send to manager
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    else:
        # All three rules pass: approve with AUTO-001
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
