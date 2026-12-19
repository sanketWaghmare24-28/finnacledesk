# Requirement Verification Questions — Module 2

Before writing the requirements, I need your answers to these questions. Each has options A to D and an "Other" choice. My recommended option is marked, with a one-sentence reason.

## Q1: Handling malformed rule headings

If the handbook has a heading that looks almost right but doesn't match the exact pattern (e.g., missing asterisks, wrong spacing), what should `split_into_rules()` do?

**A.** Skip it completely and only process perfectly formatted headings. ✓ **[Recommended]**  
*Reason: The given RULE_ID_PATTERN is strict, and the tests expect exactly 12 rules from the saved handbook, so only exact matches should be processed.*

**B.** Try to fix it and extract the rule anyway.  
**C.** Log a warning but keep processing other rules.  
**D.** Raise an exception to alert about the malformed data.  
**Other:** (please describe)

[Answer]: AA

---

## Q2: Score clamping for Chroma distances

Chroma returns cosine distances. If a distance is somehow outside [0, 1] (edge case in floating-point math), should the score be clamped?

**A.** Yes, clamp the score to [0, 1] using max(0, min(1, score)). ✓ **[Recommended]**  
*Reason: The tests expect scores between 0 and 1, and clamping handles any edge cases safely without breaking.*

**B.** No, trust Chroma's distances are always valid.  
**C.** Raise an error if distance is out of range.  
**D.** Log a warning but use the raw value.  
**Other:** (please describe)

[Answer]: AA

---

## Q3: Order of rule IDs in found_rule_ids()

When the reply mentions the same rule ID multiple times, should it appear once or multiple times in the returned list?

**A.** Each ID appears only once, in the order it's first mentioned. ✓ **[Recommended]**  
*Reason: The function returns "rule IDs" (plural but unique) in the order first named, and showing FIN-001 three times as three citations would confuse the user.*

**B.** Each ID appears as many times as it's mentioned.  
**C.** Each ID appears once, sorted alphabetically.  
**D.** Each ID appears once, in the order of best search score.  
**Other:** (please describe)

[Answer]: AA

---

## Q4: Case sensitivity for rule ID matching in found_rule_ids()

Should `found_rule_ids()` match rule IDs case-insensitively (e.g., treat "fin-001" as "FIN-001")?

**A.** No, match exactly as written (case-sensitive). ✓ **[Recommended]**  
*Reason: The handbook uses uppercase consistently (FIN-001, AUTO-001), Gemini will follow that pattern when trained on the passages, and the RULE_ID pattern expects uppercase letters.*

**B.** Yes, match case-insensitively and return the canonical form.  
**C.** Match case-insensitively but return as written in the reply.  
**D.** Only match uppercase, ignore lowercase mentions.  
**Other:** (please describe)

[Answer]: AA

---

## Q5: Empty text between rule headings

If two rule headings appear back-to-back with no text between them (or only whitespace), should that rule be included?

**A.** Yes, include it with an empty string as text. ✓ **[Recommended]**  
*Reason: The rule exists in the handbook (it has an ID and title), and the tests expect 12 rules; an empty text field is better than losing a rule entirely.*

**B.** No, skip rules with empty text.  
**C.** Raise an error because the handbook is malformed.  
**D.** Use the title as the text if text is empty.  
**Other:** (please describe)

[Answer]: AA

---

## Q6: What if the search returns fewer than TOP_K results?

Chroma might return fewer than TOP_K passages if the collection has fewer documents, or if some are filtered out. What should `search()` return?

**A.** Return all the passages Chroma found, even if fewer than TOP_K. ✓ **[Recommended]**  
*Reason: The tests use a fake index with only 4 rules, so we must handle collections smaller than TOP_K (which is 5), and "up to TOP_K" means at most, not exactly.*

**B.** Pad the results with empty passages to always return TOP_K items.  
**C.** Raise an error if fewer than TOP_K are found.  
**D.** Return an empty list if fewer than TOP_K are found.  
**Other:** (please describe)

[Answer]: AA

---

## Assumptions

I'm making these assumptions based on the given files and tests:

1. **The handbook format is stable**: All rule headings follow the exact pattern `### **[A-Z]+-\d{3} Title**` (the given RULE_ID_PATTERN). The saved handbook has exactly 12 rules, and that's what the tests expect.

2. **Chroma query returns standard format**: The collection's `query()` method returns a dict with keys `ids`, `distances`, `metadatas`, and `documents`, each holding lists in the same order.

3. **One passage per rule**: Each rule becomes exactly one passage in the index. We don't split long rules into chunks.

4. **Score calculation**: The score is `1 - distance` where distance is the cosine distance from Chroma. Since cosine distance is in [0, 2] for normalized vectors (but typically [0, 1] for similar directions), and the tests expect scores close to 1 for near-identical vectors, the formula `1 - distance` is correct.

5. **The RULE_ID pattern is used only for splitting**: In `found_rule_ids()`, I'll use the RULE_ID constant from handbook_search.py (which matches `\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply, not RULE_ID_PATTERN from build_index.py.

6. **Full_content format**: The docstring says `full_content = f"{rule_id} {title}\n\n{text}"`. This is what gets embedded and stored as the document.

7. **No special handling for made-up IDs**: The function `found_rule_ids()` simply filters: if a rule ID appears in the reply but not in the passages list, it's not returned. No validation against a master list is needed.

Please review the assumptions and answer the six questions above.

