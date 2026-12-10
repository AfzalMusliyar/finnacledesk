"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The state that flows through the agent's graph."""
    conversation: list  # list of types.Content objects
    tools: list  # the available MCP tools
    session: ClientSession  # the MCP session for calling tools
    asker_id: str  # who is asking
    ai_calls: int  # how many AI calls made so far
    steps: list  # the "What I did" lines
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list  # each tool's name and data
    reply: str  # the final answer text
    latest_model_result: dict  # the last call_model result, for routing


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and tools. Update state with the result."""
    conversation = state["conversation"]
    tools = state["tools"]
    
    result = await call_model(conversation, tools)
    
    # Append Gemini's own reply to the conversation (Gemini 3 needs it unchanged)
    conversation.append(result["content"])
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Add the AI step to the "What I did" list
    steps = state["steps"].copy()
    steps.append(ai_step(ai_calls, result))
    
    # Add token usage
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Store the reply (may be overwritten by later calls)
    reply = result["text"]
    
    return {
        **state,
        "conversation": conversation,
        "ai_calls": ai_calls,
        "steps": steps,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "reply": reply,
        "latest_model_result": result,
    }


async def tool_node(state: State) -> State:
    """Call the tools the model requested. Update state with the results."""
    latest_result = state["latest_model_result"]
    tool_calls = latest_result.get("tool_calls", [])
    
    session = state["session"]
    asker_id = state["asker_id"]
    conversation = state["conversation"]
    steps = state["steps"].copy()
    tool_results = state["tool_results"].copy()
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            error = None
        except Exception as e:
            result = None
            error = e
        
        seconds = round(time.time() - start, 2)
        
        # Add the tool step to the "What I did" list
        steps.append(tool_step(call.name, error if error else result, seconds))
        
        # Collect tool results (only successful ones go to tool_results list)
        if error is None:
            tool_results.append({"name": call.name, "data": result})
        
        # Collect for tool_reply (both successes and errors go to Gemini)
        calls_and_results.append((call, error if error else result))
    
    # Append the tool reply to the conversation
    conversation.append(tool_reply(calls_and_results))
    
    return {
        **state,
        "conversation": conversation,
        "steps": steps,
        "tool_results": tool_results,
    }


def should_continue(state: State) -> str:
    """Decide whether to call tools, or end. This is the routing edge."""
    latest_result = state["latest_model_result"]
    tool_calls = latest_result.get("tool_calls", [])
    
    # If the model asked for tools and we haven't hit the limit, call them
    if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    
    # Otherwise end (either the model answered, or we hit the limit)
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
    # Get the available tools
    tools = await list_tools(session)
    
    # Create the initial conversation
    conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Build the initial state
    initial_state: State = {
        "conversation": conversation,
        "tools": tools,
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "latest_model_result": {},
    }
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_node)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and invoke
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
