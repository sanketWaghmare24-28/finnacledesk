# G.U.I.D.E. Audit Trail: Module 3a

## Start, 2026-12-19T11:11:18Z
**Student said:** "Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code, test requirements, and data files. Created guide-docs structure.
**Decision:** Starting Requirements stage.

## Requirements, 2026-12-19T11:17:32Z
**Student said:** "i have answered"
**Done:** Reviewed answers to verification questions, wrote requirements.md covering goal, functional requirements, guardrails, and testing approach.
**Decision:** Requirements document ready for approval.

## Requirements Approval, 2026-12-19T11:37:04Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan stage.

## Execution Plan, 2026-12-19T11:43:43Z
**Student said:** "approved"
**Done:** Execution plan written, identifying one file to change (server.py), tests to run, and what won't be done.
**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-19T11:47:02Z
**Student said:** "approved"
**Done:** Code generation plan written with 10 steps covering input model, tool function, asker validation, CSV parsing, filtering, data transformation, sorting, JSON return, and testing.
**Decision:** Moving to Code and Test Run stage.

## Code and Test Run, 2026-12-19T12:01:15Z
**Student said:** "yes good"
**Done:** Implemented get_my_expense_claims tool with zero-input validation, asker metadata reading, CSV parsing with filtering, data transformation, and sorting. All tests pass: pytest (7 passed in 25.10s), tools_check.py for E017 and E012, check.py (8/8).
**Decision:** Moving to Finish stage.

## Finish, 2026-12-19T11:58:22Z
**Module complete.**

### What was built
Added `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. The tool returns an employee's own expense claims as JSON, sorted newest first by expense_date. Security is enforced at every level: the tool accepts no inputs (so the AI model cannot specify an employee ID), reads the asker from system metadata (not from model arguments), and filters CSV data to return only matching claims.

### Implementation details
- **Input validation:** Empty Pydantic model (`GetMyExpenseClaimsInput`) ensures zero parameters
- **Identity from system:** `asker_id_from(ctx)` reads from request metadata; raises ValueError if missing
- **Data filtering:** CSV rows filtered where `employee_id == asker`
- **Data transformation:** Amounts converted to integers, empty strings to null, dates kept as YYYY-MM-DD
- **Sorting:** By `expense_date` descending (newest first)
- **Logging:** Uses `logger.info()` to stderr only

### Test results
- `uv run pytest tests/test_module3a.py`: 7 passed in 25.10s
- `uv run tools_check.py --as E017`: Returns only EXP-0033 (E017's claim)
- `uv run tools_check.py --as E012`: Returns EXP-0031 and EXP-0027 (E012's claims, newest first)
- `uv run check.py`: 8/8 checks passed

### Key learning points
This module demonstrates how AI agent tools enforce data privacy through architecture: the model writes tool arguments, so a tool that must never expose cross-user data gives the model no arguments at all. Identity comes from the system (the runtime that calls the tool), never from the model's output.

### Suggestion for future work
Consider adding a tool that accepts filters (status, date range, category) while maintaining security—the model could specify "status=pending" but still see only the asker's claims.
