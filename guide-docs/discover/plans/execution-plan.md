# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**Changes:**
- Use a regex pattern `\b[Ee]\d{3}\b` to find all staff IDs in the text (word boundaries ensure we match E012 but not ME012)
- Convert all found IDs to uppercase for comparison
- Check if any found ID differs from the asker's ID
- If yes, return `{"title": "Access to other employee data denied", "reason": "I can only help you with your own claims. For questions about another employee's data, please contact the Finance team."}`
- Otherwise return None

**Why this order:** The guard must work before the agent, and it's simpler (just pattern matching, no async or graph logic).

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`.

**Changes:**
- Define a TypedDict for the graph state with: `conversation` (list of Content objects), `tools` (list of tool dicts), `steps` (list of step dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (all int), `tool_results` (list of dicts), `asker_id` (str)
- Create a StateGraph with the state type
- Add a `model_step` node that calls `call_model()`, appends the AI step, increments `ai_calls`, adds up tokens, and appends the model's reply to the conversation
- Add a `tool_step` node that calls each requested tool with `call_tool()`, appends each tool step and tool result, and appends the tool reply to the conversation
- Add a conditional edge from START to `model_step`, from `model_step` to either `tool_step` (if tools were requested and `ai_calls < MAX_AI_CALLS`) or END, and from `tool_step` back to `model_step`
- Compile and invoke the graph with the initial state
- Return a dict with `reply` (the last model text), `steps`, `ai_calls`, token counts, and `tool_results`

**Why this order:** The agent depends on the guard being done conceptually, but they're independent in code. Building the agent second lets us test both together.

## Tests to Write

No new test file needed. All tests are in the locked `tests/test_module3b.py`.

## Tests to Run

After both functions are written:
1. `uv run pytest tests/test_module3b.py` - all 7 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 from the handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI or tool steps
5. `uv run check.py` - all lines must pass

## What We Will Not Do

- **Conversation memory:** The agent starts each message fresh; memory across messages is in the full build.
- **Questions back to the user:** If the agent can't answer, it returns an empty string and the handler uses its fallback message.
- **Allow-list of employee IDs:** The guard refuses all other employee IDs; a YAML config to allow some pairs is in the full build.
- **Retry logic for tool failures:** If a tool fails, the error becomes the tool result and the model sees it; no automatic retry.
- **Streaming responses:** The agent runs the whole graph, then returns; streaming is not part of this module.

## Estimation

- Guard implementation: 10 lines (regex, comparison, return dict or None)
- Agent implementation: 60-70 lines (state type, two node functions, routing function, graph setup, invoke, return dict)
- Total: One small piece, two functions, should take one focused session
