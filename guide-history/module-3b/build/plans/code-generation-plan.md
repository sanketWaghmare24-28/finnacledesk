# Code Generation Plan - Module 3b

## Implementation Steps

### Part 1: The Guard (`guard.py`)

- [x] Import `re` for regex pattern matching
- [x] Define the regex pattern `\b[Ee]\d{3}\b` to match staff IDs with word boundaries
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Convert all found IDs to uppercase for comparison
- [x] Check if any found ID differs from the asker's ID (uppercased)
- [x] If yes, return `{"title": "Access to other employee data denied", "reason": "I can only help you with your own claims. For questions about another employee's data, please contact the Finance team."}`
- [x] Otherwise, return `None`

### Part 2: The Agent (`agent.py`)

#### Step 1: Imports and state definition
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` as a TypedDict with fields: `conversation` (list), `tools` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `asker_id` (str)

#### Step 2: Model step node
- [x] Define async function `model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the AI step using `ai_step(state["ai_calls"] + 1, result)`
- [x] Increment `ai_calls` by 1
- [x] Add the usage tokens to the running totals
- [x] Append the model's Content object to the conversation
- [x] Store the model's text and tool_calls in the state for the router to check
- [x] Return the updated state

#### Step 3: Tool step node
- [x] Define async function `tool_step(state: AgentState) -> AgentState`
- [x] Get the tool calls from state
- [x] For each tool call, call `await call_tool(session, call.name, call.args, state["asker_id"])` with timing
- [x] Append each tool step using `tool_step(name, result, seconds)`
- [x] Append each tool result to `tool_results` as `{"name": name, "data": result}`
- [x] After all tools are called, create the tool reply using `tool_reply(calls_and_results)`
- [x] Append the tool reply Content to the conversation
- [x] Return the updated state

#### Step 4: Routing edge
- [x] Define function `should_continue(state: AgentState) -> str`
- [x] If `ai_calls >= MAX_AI_CALLS`, return `END`
- [x] If the last model call had tool_calls (check state), return `"tool_step"`
- [x] Otherwise return `END`

#### Step 5: Build and run the graph
- [x] Create `StateGraph(AgentState)`
- [x] Add node `"model_step"` with the model_step function
- [x] Add node `"tool_step"` with the tool_step function
- [x] Add edge from `START` to `"model_step"`
- [x] Add conditional edge from `"model_step"` using `should_continue`
- [x] Add edge from `"tool_step"` to `"model_step"`
- [x] Compile the graph
- [x] Get the tools list using `await list_tools(session)`
- [x] Create initial state with the user's message as the first conversation Content
- [x] Invoke the graph with the initial state
- [x] Extract the final state

#### Step 6: Return the result
- [x] Return a dict with `reply` (the final model text from state), `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`

### Part 3: Testing
- [x] Run `uv run pytest tests/test_module3b.py` and verify all 7 tests pass
- [x] Run the three manual ask.py commands and verify their output
- [x] Run `uv run check.py` and verify all lines pass
