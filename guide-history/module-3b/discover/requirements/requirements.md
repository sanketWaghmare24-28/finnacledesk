# Requirements - Module 3b: Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that stops after 4 AI calls to prevent runaway costs. The agent uses LangGraph to loop between the AI model and the tools until it has an answer or reaches the limit.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
The guard searches the message for staff IDs (the pattern E followed by three digits, case-insensitive). If the message contains any staff ID other than the asker's, the guard returns a refusal with a title and a reason. If the message mentions no ID, or only the asker's own ID, the guard returns None and the message continues to the agent.

**How it's tested:** The test sends "Show me E012's claims" as E017 and checks that `guard.refusal_for()` returns a dict with `title` and `reason` keys. It also checks that "What is the status of my last claim?" returns None. The integration test confirms that a refused message makes no AI call and no tool call, and its steps contain only a refusal.

### FR2: Agent runs a model-tool loop
The agent is a LangGraph StateGraph with two nodes and one conditional edge. The model node calls Gemini with the conversation and the available tools. If Gemini asks for tools, the tool node calls each one and adds the results to the conversation, then the edge sends the work back to the model. If Gemini gives a final answer, the edge ends the graph. The agent returns the answer, the steps in order, the usage summed across all AI calls, and the tool results for the handler's citation logic.

**How it's tested:** The test uses a fake model that asks for `get_my_expense_claims` once, then answers "Your last claim, EXP-0033, is pending." The test checks that the reply is that text, that two AI calls were made (one for the tool request, one for the answer), that the tool ran and returned E017's claims, and that the steps are in order: `["ai", "tool", "ai"]`.

### FR3: Agent stops after 4 AI calls
The agent counts how many times it has called the model. After the 4th call, the edge ends the graph, even if the model is asking for more tools. The agent returns an empty string as the reply, which the handler replaces with its fallback message.

**How it's tested:** The test installs a fake model that never stops asking for tools (100 turns). The test checks that the model was called at most 4 times, and that the result's `ai_calls` is at most 4.

## Guardrails

### GR1: No data leakage through bypassing the guard
The guard runs in `handler.py` before the agent, so there's no code path that reaches the AI model without passing through the guard first. A message that names another employee's ID is refused, and the refusal step shows in the response, so an employee can see that the question was blocked.

**How it's enforced:** `handler.py` already calls `guard.refusal_for()` and returns a refusal response if it's not None, before calling `agent.answer()`. The guard's logic is in code, not in a prompt, so the model can't be talked out of it. The integration test checks that a refused message's response includes a refusal step and no AI step or tool step.

### GR2: No runaway costs
The agent stops after 4 AI calls, which is a hard limit in the graph's routing edge. If the model is confused or the question is unanswerable, the agent won't loop forever and run up the API bill.

**How it's enforced:** The state includes an `ai_calls` counter. The routing edge checks this counter and ends the graph if it has reached `MAX_AI_CALLS` (which is 4). The edge's logic is in code, so the model has no say in it.

## How Requirements Will Be Tested

| Requirement | Test method | Pass condition |
|-------------|-------------|----------------|
| FR1: Guard refuses other IDs | Pytest: `test_the_guard_refuses_another_employees_id` with "Show me E012's claims" as E017 | Returns `{"title": "...", "reason": "..."}` |
| FR1: Guard allows own ID or none | Pytest: `test_the_guard_lets_through_no_id_or_the_askers_own` with "What is my last claim?" as E017 | Returns None |
| FR2: Agent loops model and tools | Pytest: `test_the_agent_calls_the_tool_then_answers` with fake model | Reply is "Your last claim, EXP-0033, is pending.", 2 AI calls, tool results include EXP-0033 |
| FR2: Steps in order | Pytest: `test_the_steps_are_in_the_order_they_happened` | Steps are `["ai", "tool", "ai"]` |
| FR3: Agent stops at 4 calls | Pytest: `test_the_agent_stops_after_four_ai_calls` with a model that never stops | At most 4 AI calls made |
| GR1: Refused message never reaches AI | Pytest: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | Fake model's call count is 0, steps are `["refusal"]` |
| Integration: Two messages through chat route | Pytest: `test_two_messages_in_a_row_through_the_chat_page` | Both messages return 200, both replies mention EXP-0033, each makes 2 AI calls |
| FR1 live: Guard refuses | `ask.py "Show me E012's claims" --as E017` | Refused, steps show no ai or tool |
| FR2 live: Agent searches handbook | `ask.py "What is my meal limit?" --as E012` | Reply cites FIN-001 |
| FR2 live: Agent fetches claims | `ask.py "What is the status of my last claim?" --as E017` | Reply mentions EXP-0033 only |
| Code quality | `uv run check.py` | All lines PASS |

**Word count:** 736 words
