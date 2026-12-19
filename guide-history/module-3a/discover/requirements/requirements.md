# Requirements: Module 3a — Expense Claims Tool

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims as JSON. The tool enforces data privacy: an employee can never see another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

**FR1: Return only the asker's claims**
The tool returns all expense claims where `employee_id` matches the asker, sorted by `expense_date` newest first (descending). If the asker has no claims, return an empty JSON list `[]`.

**FR2: Zero inputs**
The tool accepts no input parameters. The Pydantic input model has no fields, preventing the AI model from specifying an employee ID in any form.

**FR3: Read asker from system metadata**
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is None or missing, the tool raises an error stating "asker_id is required".

**FR4: JSON response with all claim fields**
Each claim in the response includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are in ISO format (YYYY-MM-DD). Amounts are integers in rupees. Empty CSV fields become `null` in JSON.

**FR5: Clear tool description for the AI model**
The tool's docstring describes what it returns (a JSON list of expense claims), each field and its type, date format (YYYY-MM-DD), amount unit (rupees), and explicitly states the tool takes no input.

## Guardrails

**G1: No cross-employee data access**
The tool's code filters claims by `asker_id` from the system metadata before returning results. The AI model has no way to request another employee's data because the tool accepts no inputs.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only claim EXP-0033 (their own).

**G2: Refuse requests with no asker**
If `asker_id` is missing from the request metadata, the tool raises an error immediately, before reading any CSV data.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without metadata and verifies an error is returned with "asker" in the message.

**G3: Logging to stderr only**
The MCP server communicates over stdout using JSON-RPC. Any print to stdout breaks the connection. All logging goes to `logger` (stderr) only.

**Test:** Verified manually during test runs; no "Failed to connect" errors from the MCP runtime.

**G4: Input validation with Pydantic**
A Pydantic `BaseModel` with no fields validates the tool's empty input, ensuring type safety and automatic rejection of unexpected arguments.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's JSON schema has no properties.

## How Requirements Are Tested

- **FR1 & G1:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify filtering and sorting.
- **FR2 & G4:** `test_the_tool_takes_no_inputs` checks the tool schema has no input properties.
- **FR3 & G2:** `test_a_call_with_no_asker_is_refused` verifies error handling for missing asker.
- **FR4:** `test_each_claim_has_the_described_fields` validates all fields are present and date format is correct.
- **FR5:** Manual verification that the docstring matches the implementation.

All tests run with `uv run pytest tests/test_module3a.py`. Additional validation with `uv run tools_check.py --as E017` and `--as E012` to test live tool calls through the MCP server.
