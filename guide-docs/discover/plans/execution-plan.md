# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function and its input model.

**Where:** After the existing `search_handbook` tool, below the comment "Module 3a: add the get_my_expense_claims tool below this line."

**Why:** This is the MCP server file where all tools are declared. The module requires adding exactly one tool here.

## Tests to Write

No new test files. The module provides `tests/test_module3a.py`, which is locked and covers all requirements:
- Tool exists and is listed by the MCP server
- Filtering: each employee sees only their own claims
- Sorting: claims come newest first by expense_date
- Schema: tool accepts no inputs
- Security: calls with no asker are refused
- Data: all required fields are present in correct format

## What Will Not Be Done

**No changes to these given files:**
- `mcp_runtime.py` — already passes asker_id in request metadata
- `handler.py` — module 3b will add the agent that decides when to call this tool
- `tests/test_module3a.py` — locked; we don't modify it
- `data/expense_claims.csv` or `data/employees.csv` — given data

**No new functionality beyond the requirement:**
- No caching of CSV data (read fresh each call for simplicity)
- No validation that asker_id exists in employees.csv (requirement says unknown employees get empty list)
- No aggregation or filtering by status/category (tool returns all claims for the asker)
- No pagination (the sample data has few claims per employee)

## Work Units

This module has one unit of work:
1. Add `get_my_expense_claims` tool to the MCP server with its input model and CSV-reading logic

After implementation, verify with:
- `uv run pytest tests/test_module3a.py`
- `uv run tools_check.py --as E017` (should show EXP-0033 only)
- `uv run tools_check.py --as E012` (should show EXP-0031, EXP-0027)
- `uv run check.py`
