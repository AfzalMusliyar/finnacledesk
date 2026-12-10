# Execution plan: Module 3b

## Files to change

1. **guard.py** - Implement `refusal_for(text, asker_id)`
   - Use regex `r'\b[Ee]\d{3}\b'` to find all staff IDs in the text
   - If any found ID differs from the asker's ID (case-insensitive comparison), return `{"title": "Access denied", "reason": "You cannot view another employee's information."}`
   - Otherwise return `None`

2. **agent.py** - Implement `answer(session, text, asker_id)`
   - Define a TypedDict for the state with fields: conversation, ai_calls, steps, input_tokens, output_tokens, total_tokens, tool_results, reply, latest_model_result
   - Create a `StateGraph` with two nodes: `model_step` and `tool_step`
   - Set the entry point to `model_step`
   - Add a conditional edge from `model_step` that routes to `tool_step` if tools were requested and `ai_calls < MAX_AI_CALLS`, otherwise to `END`
   - Add an edge from `tool_step` back to `model_step`
   - Compile and invoke the graph with the initial state
   - Return the final state as a dict with reply, steps, ai_calls, tokens and tool_results

## Work order

1. Fill in `guard.refusal_for()` in guard.py (simple regex check, 10-15 lines)
2. Fill in `agent.answer()` in agent.py:
   - Define the state TypedDict
   - Write `model_step(state)` function: list tools, call the model, append result to conversation, increment ai_calls, add ai_step, update tokens
   - Write `tool_step(state)` function: call each tool, collect results, append tool_reply to conversation, add tool_step for each, collect tool_results
   - Write `should_continue(state)` routing function: check if model asked for tools and ai_calls < MAX_AI_CALLS
   - Build the StateGraph with these nodes and edges
   - Invoke the graph and extract the return dict
3. Run the tests to verify both functions work together

## Tests to write

No new test files needed. The locked test file `tests/test_module3b.py` covers all requirements.

## What I will NOT do

- Conversation memory across messages (the full build has this; this module starts fresh each time)
- Asking clarification questions back to the user
- A YAML allow-list of approved questions
- Changing any of the given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, or the test file
- Adding extra dependencies (langgraph 1.2.16 is already installed)

