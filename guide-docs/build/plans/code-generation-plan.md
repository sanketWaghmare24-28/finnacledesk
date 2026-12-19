# Code Generation Plan: Module 3a

## Steps

### 1. Create the input validation model
- [x] Add `GetMyExpenseClaimsInput` class (Pydantic BaseModel with no fields)
- [x] This enforces that the tool accepts no arguments from the AI model

### 2. Add the tool function
- [x] Define `get_my_expense_claims` function with `@mcp.tool()` decorator
- [x] Add `ctx: Context` parameter to access request metadata
- [x] Write comprehensive docstring for the AI model describing:
  - What the tool returns (JSON list of expense claims)
  - Each field: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
  - Date format (YYYY-MM-DD)
  - Amount unit (rupees, as integers)
  - That it takes no input and returns only the asker's claims

### 3. Implement asker validation
- [x] Get asker_id using `asker_id_from(ctx)`
- [x] If asker_id is None, raise error with message "asker_id is required"
- [x] Log the call with asker_id to stderr using `logger.info()`

### 4. Read and parse CSV
- [x] Import csv module at top of file
- [x] Open `data/expense_claims.csv` relative to project folder (using Path)
- [x] Use csv.DictReader to parse with headers
- [x] Handle FileNotFoundError (return empty list if CSV doesn't exist)

### 5. Filter claims for the asker
- [x] Iterate through CSV rows
- [x] Keep only rows where `employee_id` equals `asker_id`
- [x] Convert each matching row to a dictionary with all fields

### 6. Transform data types
- [x] Keep dates as strings (already in YYYY-MM-DD format)
- [x] Convert amount field from string to integer
- [x] Convert empty string fields to None (Python's None becomes JSON null)

### 7. Sort claims newest first
- [x] Sort the list by `expense_date` in descending order
- [x] Use ISO date format's lexicographic sorting (YYYY-MM-DD sorts correctly as strings)

### 8. Return JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` (like search_handbook does)
- [x] Return the JSON string

### 9. Run all tests
- [x] `uv run pytest tests/test_module3a.py` — all tests pass
- [x] `uv run tools_check.py --as E017` — shows only EXP-0033
- [x] `uv run tools_check.py --as E012` — shows EXP-0031 and EXP-0027
- [x] `uv run check.py` — all checks pass

### 10. Document test results
- [x] Quote actual test output in test report
- [x] Verify all success criteria are met
