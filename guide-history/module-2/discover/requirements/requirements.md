# Requirements — Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches a vector index to find relevant handbook rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources—never made-up rule IDs.

## Functional Requirements

### FR1: Split the handbook into rules
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of rule dictionaries, one per rule, in handbook order. Each rule has:
- `rule_id`: the uppercase ID like FIN-001
- `title`: the rule's title like "Meals"
- `text`: the rule's content from after its heading to before the next heading, whitespace trimmed
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

Only headings matching the given `RULE_ID_PATTERN` (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) are processed. Malformed headings are skipped. Empty text between headings is kept as an empty string.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass. The saved handbook produces exactly 12 rules. FIN-001's text contains "2,500" but not "FIN-003".

### FR2: Search the handbook by question
`search(question)` in `handbook_search.py` takes a question string, embeds it using `embed_question()`, queries the Chroma collection via `open_collection()`, and returns up to TOP_K (5) passages, best match first. Each passage dict includes:
- `rule_id`, `title`, `text`, `source` from metadata
- `score`: 1 minus the cosine distance, clamped to [0, 1]

If the collection has fewer than TOP_K documents, all found passages are returned.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. The fake embedder points at FIN-003, which comes first with score > 0.99. All scores are sorted descending and in [0, 1].

### FR3: Filter citations to real rule IDs
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts all rule IDs from the reply text that match the `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`), filters to only those IDs present in the passages list, and returns them in the order the reply first mentions them (duplicates removed, case-sensitive matching).

A made-up rule ID like FIN-099 that isn't in the passages is never returned.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass. Reply "Per FIN-099 and FIN-001, meals are covered (FIN-001)." with passages [FIN-001, FIN-003] returns ["FIN-001"]. The handler shows no citation for FIN-099.

## Guardrails

**G1: No API keys in code or logs**  
The `.env` file is never opened, printed, or searched. Keys stay in environment variables. The key-check command searches only staged files.

**How enforced:** Code never touches `.env`. The workflow's Finish stage runs `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit.

**Test:** At Finish, the key-check command prints no file names (exit status is non-zero for grep, meaning "no match").

**G2: Only real rule IDs appear as sources**  
Citations shown to the user contain only rule IDs that `search()` returned. If Gemini invents a rule ID not in the search results, it is filtered out by `found_rule_ids()`.

**How enforced:** `found_rule_ids()` checks each extracted ID against the passages list before including it in the return value. `handler.py` builds citations only from the returned IDs.

**Test:** Success criterion 4: asking about FIN-099 (which doesn't exist) shows no citation for FIN-099. The test `test_a_made_up_rule_is_never_shown_as_a_source` verifies this.

**G3: No changes to given helpers or pinned versions**  
The given functions (`clean_markdown`, `download_handbook`, `embed_passages`, `build_index`, `open_collection`, `embed_question`), the download/embedding flow, and `chromadb==1.5.9` remain unchanged.

**How enforced:** Code review during execution plan. Only the three specified functions are filled.

**Test:** Visual inspection during code generation plan approval. `uv run check.py` verifies no syntax errors or import issues.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Split rules | `pytest tests/test_module2.py` (first two tests) | 12 rules extracted, FIN-001 has correct text boundaries |
| FR2: Search | `pytest tests/test_module2.py` (search tests) | Fake embedder finds FIN-003 first with score > 0.99 |
| FR3: Filter IDs | `pytest tests/test_module2.py` (citation tests) | FIN-099 never appears, only FIN-001 returned |
| FR1+FR2 integration | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| FR2+FR3 integration | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001, no other unexpected IDs |
| G2: No fake IDs | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 shown |
| G1: No keys leaked | Key-check command on staged files | Prints no file names |
| All code quality | `uv run check.py` | All checks pass |

