# Requirement Verification Questions - Module 3b

## Questions

### 1. Staff ID pattern matching
**Question:** Should the guard match staff IDs only as complete words (E012 is a match, but ME012 is not), or should it find them anywhere in the text?

**Options:**
- A: Match only complete words, so "my E012" matches but "code-E012" does not (recommended)
- B: Match anywhere, so "code-E012" and "id:E012!" also match
- C: Match only when preceded by space or start of text, followed by space, end of text or punctuation
- D: Other (please describe)

**Why I recommend A:** The pattern `\bE\d{3}\b` (word boundaries) catches natural uses like "Show me E012's claims" but not false positives inside other identifiers or codes.

[Answer]: 

---

### 2. When multiple staff IDs appear
**Question:** If the message mentions several staff IDs, such as "Compare E012 and E015", should the guard refuse if any of them is not the asker, or only if all are different?

**Options:**
- A: Refuse if any ID other than the asker's appears (recommended)
- B: Refuse only if all IDs are different from the asker's (allow "Compare my E017 and E012")
- C: Allow it; this is a comparison question, not asking for another employee's private data
- D: Other (please describe)

**Why I recommend A:** The simplest and safest rule is "no other employee IDs at all". The model hasn't been told how to compare or aggregate data, and the guard's job is to stop questions that might leak data.

[Answer]: 

---

### 3. Refusal message tone
**Question:** What tone should the refusal message have?

**Options:**
- A: Formal and direct: "Access denied. You may only view your own expense claims." (recommended)
- B: Polite and explanatory: "I can only help you with your own claims. For questions about another employee's data, please contact the Finance team."
- C: Brief: "You can only ask about your own claims."
- D: Other (please describe)

**Why I recommend B:** The student guide shows the desk as helpful and conversational. A refusal should explain why, not just say no, so the employee understands what's allowed.

[Answer]: 

---

### 4. What counts as one AI call
**Question:** The agent stops after 4 AI calls. If the model asks for three tools in one reply, is that one AI call or three?

**Options:**
- A: One AI call, because it's one request to Gemini (recommended)
- B: Three AI calls, one per tool requested
- C: Other (please describe)

**Why I recommend A:** `call_model()` is one HTTP request to Gemini's API, so counting it as one call makes the most sense. The model can request multiple tools in parallel in one turn.

[Answer]: 

---

### 5. What happens when the agent stops at the limit
**Question:** If the agent reaches 4 AI calls without an answer, what reply should it return?

**Options:**
- A: An empty string; `handler.py` will replace it with "I couldn't answer that here. Please contact the Finance team." (recommended)
- B: A message saying the model took too many steps
- C: The last thing the model said, even if it's not a final answer
- D: Other (please describe)

**Why I recommend A:** The handler already has a fallback message for when the agent returns no reply. Keeping that pattern is simpler than adding a new message here.

[Answer]: 

---

### 6. LangGraph state structure
**Question:** The state needs to track the conversation, the steps, the usage and whether to continue. Should it be a TypedDict or a Pydantic model?

**Options:**
- A: TypedDict, because it's simpler and the state stays inside one function (recommended)
- B: Pydantic BaseModel, for validation
- C: A plain dict with no type hints
- D: Other (please describe)

**Why I recommend A:** LangGraph works with both, but a TypedDict is lighter and enough for this module. The agent doesn't share state across messages or validate it against a schema elsewhere.

[Answer]: 

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **Case insensitivity:** Staff IDs are case-insensitive (E012 and e012 are the same), as the test shows.

2. **The asker's own ID is always allowed:** If E017 types "Show me E017's claims", that's fine; the guard only refuses other employees' IDs.

3. **The edge logic is simple:** After a tool call, always go back to the model. After an AI call with no tools requested, or after 4 AI calls total, end.

4. **Tool errors don't stop the agent:** If a tool fails, the error becomes the tool result, and the model gets another chance to answer. The agent only stops on the AI call limit, not on a tool failure.

5. **The steps list is append-only:** Each AI call adds one `ai_step()`, and each tool call adds one `tool_step()`, in the order they happen.

6. **The conversation includes every message:** The user's question, every model reply (including when it only asks for tools), and every tool result, all go into the conversation list that `call_model()` receives.

7. **The agent doesn't need to filter tool results before showing them to the model:** The MCP server already enforces that `get_my_expense_claims` only returns the asker's data, through the `_meta` field.
