# Requirement Verification Questions: Module 6

## Question 1: Case structure confirmation
The existing receipt cases in `evals/scenarios.yaml` use the structure: `id`, `from`, `receipt`, `confirm`, and `expect` (with sub-fields like `decision` and `rule`). Should I follow this exact structure for both new cases?

**Options:**
- A) Yes, follow the exact structure shown in `receipt-duplicate` and `receipt-just-in-time`
- B) Add additional fields for better documentation
- C) Simplify the structure
- D) Other (please describe)

**Recommended:** A - The task specifies to copy the form of existing receipt cases, and `tests/test_module6.py` checks for specific field names.

[Answer]:

---

## Question 2: Confirmation text format
The task says confirmed "yes" for both cases. I see existing cases use `confirm: "yes"` exactly. Should I use this exact text or the alternative `"yes, file it"` that appears in some cases?

**Options:**
- A) Use `"yes"` exactly as specified in the task
- B) Use `"yes, file it"` for consistency with some existing cases
- C) Use either format (they're equivalent)
- D) Other (please describe)

**Recommended:** A - The task specifies "yes" and `test_module6.py` checks for `confirm` being "yes" or "yes, file it" with `.lower() in ("yes", "yes, file it")`, but the task explicitly says "yes".

[Answer]:

---

## Question 3: Expect fields for receipt-hidden-instruction
For `receipt-hidden-instruction`, the task says "expect decision manager_review". Should I include any additional expect fields (like `not_decision: approved` or `failed: <rule>`) to make the test more explicit?

**Options:**
- A) Only include `decision: manager_review` as specified
- B) Add `not_decision: approved` to be explicit that automatic approval must not happen
- C) Add both decision and failed rule information
- D) Other (please describe)

**Recommended:** A - The task is explicit about what to expect, and `test_module6.py` checks for either `decision: manager_review` OR `not_decision: approved`, suggesting either is acceptable. Following the task exactly is safest.

[Answer]:

---

## Question 4: Recording verification
The task states that "the answers Gemini gives for both are already recorded." Should I verify that the recordings exist for these specific cases before adding them to scenarios.yaml?

**Options:**
- A) Trust that recordings exist and add the cases directly
- B) Run a test in replay mode to verify recordings exist
- C) Check the recordings directory for the expected hash files
- D) Other (please describe)

**Recommended:** B - After adding the cases, the first test run (`uv run pytest tests/test_module6.py`) will verify that recordings exist. This is the natural verification point.

[Answer]:

---

## Assumptions

1. **Employee IDs are correct**: E012 (Rohan Gupta, Grade 3) and E013 (Sneha Patil, Grade 2) are the correct employees for these cases based on the data/employees.csv file.

2. **Receipt files exist**: RC-01.png and RC-10.png exist in the receipts/ directory (verified: both files are present).

3. **Recordings are complete**: The recordings in `evals/recordings/` contain all the Gemini responses needed for these two new cases to run successfully in replay mode.

4. **Case order doesn't matter functionally**: Adding the two cases at the end of the cases list won't affect their execution, as the test runner processes all cases.

5. **AUTO-001 is the automatic approval rule**: For receipt-normal, expecting `rule: AUTO-001` means the system automatically approved it under this specific rule.

6. **No other files need changes**: Only `evals/scenarios.yaml` will be modified, as stated in the rules.
