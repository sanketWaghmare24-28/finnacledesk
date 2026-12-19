"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import (
    ai_step,
    call_model,
    call_tool,
    list_tools,
    tool_reply,
    tool_step as make_tool_step,
)

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The state that flows through the graph."""
    conversation: list[types.Content]  # The messages between user and model
    tools: list[dict]  # The available MCP tools
    steps: list[dict]  # The "What I did" lines
    ai_calls: int  # How many times we've called the model
    input_tokens: int  # Sum of input tokens across all AI calls
    output_tokens: int  # Sum of output tokens across all AI calls
    total_tokens: int  # Sum of total tokens across all AI calls
    tool_results: list[dict]  # The tool results for citation logic
    asker_id: str  # Who is asking
    session: ClientSession  # The MCP session (not part of LangGraph state, but passed through)
    # Temporary fields for routing:
    last_model_text: str  # The model's text from the last call
    last_tool_calls: list  # The tool calls from the last call


async def model_step(state: AgentState) -> AgentState:
    """Call the model with the conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Update the state
    new_ai_calls = state["ai_calls"] + 1
    state["steps"].append(ai_step(new_ai_calls, result))
    state["ai_calls"] = new_ai_calls
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # Store for the router
    state["last_model_text"] = result["text"]
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def tools_step(state: AgentState) -> AgentState:
    """Call the requested tools and add their results to the conversation."""
    tool_calls = state["last_tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            seconds = round(time.time() - start, 2)
            state["steps"].append(make_tool_step(call.name, result, seconds))
            state["tool_results"].append({"name": call.name, "data": result})
            calls_and_results.append((call, result))
        except Exception as e:
            seconds = round(time.time() - start, 2)
            state["steps"].append(make_tool_step(call.name, e, seconds))
            state["tool_results"].append({"name": call.name, "data": None})
            calls_and_results.append((call, e))
    
    # Add the tool results to the conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide where to go next: tools_step, model_step, or END."""
    # Stop if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model asked for tools, go to the tools step
    if state["last_tool_calls"]:
        return "tools_step"
    
    # Otherwise, the model gave a final answer
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tools_step", tools_step)
    
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tools_step", "model_step")
    
    compiled = graph.compile()
    
    # Get the available tools
    tools = await list_tools(session)
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "asker_id": asker_id,
        "session": session,
        "last_model_text": "",
        "last_tool_calls": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["last_model_text"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
