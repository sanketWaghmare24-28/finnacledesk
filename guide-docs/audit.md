# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-20T14:21:38Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the project structure, existing eval cases, test requirements and workflow. Created guide-docs/ structure for Module 6.
**Decision:** Starting Module 6 to add two eval cases for receipt processing.

## Requirements, 2026-12-20T14:23:29Z
**Student said:** "approved"
**Done:** Questions written to requirement-verification-questions.md, following option A for all: exact structure, "yes" confirmation, only specified expect fields, verify recordings through tests.
**Decision:** Approved to proceed with requirements document.

## Requirements, 2026-12-20T14:24:36Z
**Student said:** "approved"
**Done:** Wrote requirements.md covering the goal (complete eval suite for receipts), two functional requirements (normal receipt auto-approved, hidden-instruction receipt to manager), replay mode operation, and three guardrails (file isolation, exact IDs, no keys). Each requirement mapped to its test method.
**Decision:** Requirements approved; proceeding to execution plan.

## Execution plan, 2026-12-20T14:26:03Z
**Student said:** "next"
**Done:** Wrote execution-plan.md identifying scenarios.yaml as the only file to change, specifying the two case entries to add with their exact YAML structure, listing four tests to run, and explicitly stating what will not be done.
**Decision:** Execution plan approved; proceeding to code generation plan.

## Code generation plan, 2026-12-20T14:31:03Z
**Student said:** "next"
**Done:** Wrote code-generation-plan.md with 9 steps: read scenarios.yaml, add both case entries with proper YAML, save and verify syntax, run the four test commands, and write a test report quoting real output.
**Decision:** Code generation plan approved; proceeding to code and test run.

## Code and test run, 2026-12-20T14:37:27Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added two cases to scenarios.yaml (receipt-normal and receipt-hidden-instruction). All tests passed: module 6 tests (3 passed in 3.81s), full eval suite in replay mode (14 of 14 passed, 0% hallucination rate, $0.0090 estimated cost, 3.73s median latency), all project tests (62 passed), and code quality checks (9/9 passed). Wrote test report with quoted output.
**Decision:** Code and test run complete; student approved to proceed with Finish stage tasks (update state/audit, stage files, check for keys, commit).
