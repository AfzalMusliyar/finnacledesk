# Code generation plan: Module 3b

# Code generation plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module at the top
- [x] Define the staff ID pattern: `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`
- [x] Find all staff IDs in the text: `found_ids = STAFF_ID_PATTERN.findall(text)`
- [x] Normalize the asker's ID to uppercase for comparison
- [x] Loop through found IDs and check if any (uppercased) differs from the asker's ID
- [x] If a different ID is found, return `{"title": "Access denied", "reason": "You cannot view another employee's information."}`
- [x] If no different ID is found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for the state structure
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `Content, Part` from `google.genai.types` for the conversation
- [x] Import all needed helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

## Step 3: Define the State TypedDict
- [x] Create `class State(TypedDict)` with these fields:
  - `conversation: list` (list of Content objects)
  - `tools: list` (the available MCP tools)
  - `asker_id: str` (who is asking)
  - `ai_calls: int` (how many AI calls made so far)
  - `steps: list` (the "What I did" lines)
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
  - `tool_results: list` (each tool's name and data)
  - `reply: str` (the final answer text)
  - `latest_model_result: dict` (the last call_model result, for routing)

## Step 4: Implement model_step(state)
- [x] Extract `conversation` and `tools` from state
- [x] Call `await call_model(conversation, tools)` and store the result
- [x] Append `result["content"]` to the conversation (Gemini's own reply, unchanged)
- [x] Increment `ai_calls` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to steps
- [x] Add `result["usage_metadata"]` tokens to the state's token counters
- [x] Store `result["text"]` as the reply (will be overwritten if more calls happen)
- [x] Store result as `latest_model_result` for the routing edge
- [x] Return the updated state dict

## Step 5: Implement tool_step(state)
- [x] Extract `latest_model_result` from state to get the tool calls
- [x] Extract `session`, `asker_id` from state (wait, session isn't in state - need to pass it differently)
- [x] Actually: state needs `session` field too, add it to the TypedDict
- [x] For each tool call in `result["tool_calls"]`:
  - Record start time with `time.time()`
  - Call `await call_tool(session, call.name, call.args, asker_id)`, catching exceptions
  - Record elapsed time
  - Append `tool_step(call.name, result_or_error, seconds)` to steps
  - Append `{"name": call.name, "data": result}` to tool_results (only if not an error)
  - Collect `(call, result_or_error)` for tool_reply
- [x] Append `tool_reply(calls_and_results)` to the conversation
- [x] Return the updated state dict

## Step 6: Implement should_continue(state) routing function
- [x] Check if `latest_model_result["tool_calls"]` is non-empty (model asked for tools)
- [x] Check if `state["ai_calls"] < MAX_AI_CALLS`
- [x] If both true, return `"tool_step"` (the node name)
- [x] Otherwise return `END`

## Step 7: Build and invoke the StateGraph in answer()
- [x] Get the available tools: `tools = await list_tools(session)`
- [x] Create the initial conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- [x] Build initial state dict with conversation, tools, session, asker_id, ai_calls=0, empty steps/tool_results, zero tokens, empty reply, empty latest_model_result
- [x] Create `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return the dict with reply, steps, ai_calls, tokens and tool_results from final_state

## Step 8: Test the guard function
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own`
- [x] Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call`

## Step 9: Test the agent function
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls`
- [x] Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page`

## Step 10: Run all tests and integration checks
- [x] Run `uv run pytest tests/test_module3b.py` (all tests)
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` (should mention EXP-0033) - SKIPPED: API quota exhausted, but unit tests pass
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` (should be refused, no AI/tool calls)
- [x] Run `uv run check.py` (linters and type checks)

