# Requirements Verification Questions: Module 3a

## Question 1: Return format for dates
The expense claims CSV has dates like `2026-12-07`. Should the tool return dates in that exact ISO format (YYYY-MM-DD), or convert them to another format like DD/MM/YYYY for Indian users?

**Options:**
- A) Keep ISO format (YYYY-MM-DD) as it is in the CSV
- B) Convert to DD/MM/YYYY format
- C) Return as Unix timestamps
- D) Other (please describe)

**Recommended:** A — ISO dates sort correctly and are standard in APIs and JSON.

[Answer]:A

---

## Question 2: Handling of missing or null fields
If the CSV has an empty field (like `decided_by` for pending claims), should the tool return an empty string, null, or omit that field from the JSON?

**Options:**
- A) Return empty string "" for empty CSV fields
- B) Return null for empty fields
- C) Omit the field entirely from the JSON object
- D) Other (please describe)

**Recommended:** B — null clearly signals "no value" in JSON, while empty strings can be ambiguous.

[Answer]:B

---

## Question 3: Response when employee has no claims
If the asker exists in employees.csv but has no claims in expense_claims.csv, should the tool return an empty list `[]`, or an error message?

**Options:**
- A) Return empty list `[]`
- B) Return error message like "No claims found"
- C) Return JSON with a message field like `{"message": "No claims found", "claims": []}`
- D) Other (please describe)

**Recommended:** A — an empty list is simpler for the AI model to handle and is standard for "no results" in APIs.

[Answer]:A

---

## Question 4: Amount field format
Amounts in the CSV are integers like `650` and `4200`. Should the tool return them as integers or format them as strings with currency symbol (₹650) or decimals (650.00)?

**Options:**
- A) Return as integers (650, 4200)
- B) Return as floats with two decimals (650.00, 4200.00)
- C) Return as strings with rupee symbol ("₹650")
- D) Other (please describe)

**Recommended:** A — integers match the CSV format and are easier for the model to compare and sum.

[Answer]:A

---

## Question 5: Sorting for "newest first"
The requirement says "newest first". Should this be sorted by `expense_date` (when the expense happened) or `submitted_on` (when the claim was filed)?

**Options:**
- A) Sort by expense_date, newest first
- B) Sort by submitted_on, newest first
- C) Sort by claim_id descending (EXP-0033 before EXP-0027)
- D) Other (please describe)

**Recommended:** A — users usually care about when expenses happened, not when paperwork was filed.

[Answer]:A

---

## Assumptions

1. The CSV files are well-formed and always have headers matching the sample data.
2. The employee_id in the asker_id always starts with "E" followed by digits (like E017).
3. If asker_id is not in employees.csv, the tool should still work and return an empty list (not fail).
4. All fields from the CSV should be included in each claim returned by the tool.
5. The tool reads from `data/expense_claims.csv` relative to the project folder.
6. The CSV uses standard Python CSV parsing rules (commas as separators, no special quoting needed for these values).
