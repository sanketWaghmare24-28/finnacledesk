# Execution Plan — Module 2

## Files to Change

### 1. `build_index.py` - Fill `split_into_rules(text)`
**What changes:** Replace the `NotImplementedError` with code that uses the given `RULE_ID_PATTERN` regex to find all rule headings, extract each rule's ID and title from the heading, and capture the text from after the heading to before the next heading.

**Why this order:** This function must work first because `build_index.py` needs it to process the handbook before embedding, and the tests for the other two functions depend on having rules to work with.

### 2. `handbook_search.py` - Fill `search(question)`
**What changes:** Replace the `NotImplementedError` with code that calls `embed_question(question)` to get the question's vector, calls `open_collection()` to get the Chroma collection, runs `collection.query()` with the vector and `n_results=TOP_K`, and builds a list of passage dicts with metadata fields plus score (1 minus distance, clamped to [0, 1]).

**Why this order:** After splitting works, the search function is next because it provides the passages that the third function filters. The handler already calls this function.

### 3. `handbook_search.py` - Fill `found_rule_ids(reply, passages)`
**What changes:** Replace the `NotImplementedError` with code that uses the `RULE_ID` regex to find all rule IDs in the reply text, builds a set of rule IDs from the passages list, filters the found IDs to only those in the passages, and returns them in order (first mention only, no duplicates).

**Why this order:** Last because it depends on having valid passages from `search()` to filter against. The handler uses this to decide which citations to show.

## Tests to Run

**After each function:**
- `uv run pytest tests/test_module2.py::<specific_test>` - Run the tests for that specific function to verify it works before moving to the next function.

**After all three functions:**
1. `uv run pytest tests/test_module2.py` - All tests should pass (6 passed, 1 skipped for the live test).
2. `uv run build_index.py` - Should download (or use saved) handbook, split into 12 rules, embed them, and store in Chroma, ending with "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` - Should search the handbook, cite FIN-001, and show ₹2,500 (not $75).
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citation for FIN-099.
5. `uv run check.py` - All 8 checks should pass.

## What We Will Not Do

- **Not changing the given functions:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`, and `open_collection()`, `embed_question()` in `handbook_search.py` stay as they are.

- **Not changing handler.py, main.py, or ui/:** The desk, server, and chat page already use the three functions we're filling. No changes needed there.

- **Not modifying the locked test file:** `tests/test_module2.py` is locked. If we want additional tests, we create a new file like `tests/test_module2_extra.py`.

- **Not changing dependencies:** `chromadb==1.5.9` and all other pinned versions in `pyproject.toml` stay as they are.

- **Not adding features beyond the scope:** No query expansion, no re-ranking, no caching, no relevance threshold filtering. Just the three functions as their docstrings describe.

