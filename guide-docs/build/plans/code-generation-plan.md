# Code Generation Plan — Module 2

## Steps

### Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text start position (after the heading line) and end position (start of next heading or end of text)
- [x] Extract and strip the text between headings
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass

### Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from the query result (they're lists of lists, take index [0])
- [x] Build passage dicts: for each result, combine metadata fields with score = max(0, min(1, 1 - distance))
- [x] Return the passages list (already in best-first order from Chroma)
- [x] Test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass

### Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Build a set of rule IDs from the passages list: `{p["rule_id"] for p in passages}`
- [x] Filter the found IDs to keep only those in the passages set
- [x] Remove duplicates while preserving order (use dict.fromkeys() trick or manual deduplication)
- [x] Return the filtered list of rule IDs
- [x] Test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass

### Step 4: Run all tests
- [x] Run `uv run pytest tests/test_module2.py` - confirm all 6 tests pass, 1 skipped
- [x] Quote the exact pytest summary line in the test report

### Step 5: Build the index
- [x] Run `uv run build_index.py` - confirm it ends with "Rules indexed: 12"
- [x] Quote the final lines showing the rule count

### Step 6: Test with real questions via ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Confirm it cites FIN-001 and shows ₹2,500 (not $75 USD)
- [x] Quote the citations section from the JSON output
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Confirm no citation for FIN-099 appears
- [x] Quote the citations field (should be absent or empty)

### Step 7: Run check.py
- [x] Run `uv run check.py` - confirm all 8 checks pass (8/8)
- [x] Quote the final "Results:" line

