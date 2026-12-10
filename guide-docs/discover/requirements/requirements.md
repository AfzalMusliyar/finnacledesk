# Requirements: Module 3b - The guard and the agent

## Goal
Build two functions that together give FinnacleDesk an AI agent with privacy and cost guardrails. The guard blocks questions about other employees' data before any AI call. The agent runs a small loop where the AI model chooses tools, the desk calls them, and the model answers from what the tools returned, stopping after at most 4 AI calls.

## Functional requirements

### FR1: Guard refuses other employees' staff IDs
The guard function `refusal_for(text, asker_id)` searches the message text for staff IDs in the format `E` followed by exactly 3 digits (case-insensitive: E012 or e012). If it finds a staff ID that is not the asker's own ID, it returns a dict with `title` and `reason` keys, both human-readable strings. If the message names no staff ID, or only the asker's own ID, it returns `None` and the message continues to the agent.

**Test:** A message "Show me E012's claims" from E017 is refused with a title and a reason. A message "What is the status of my last claim?" from E017, or "Show me E017's claims" from E017, is not refused (returns None).

### FR2: Agent loops with model and tool steps
The agent function `answer(session, text, asker_id)` builds a LangGraph `StateGraph` with two nodes (model_step and tool_step) and routing edges. The state holds the conversation (a list of Gemini `Content` objects), how many AI calls have been made, the steps for the "What I did" display, token usage totals, and tool results. The model step calls `call_model()` from model_tools.py with the conversation and the available tools. If the model asks for tools and fewer than MAX_AI_CALLS (4) calls have been made, the edge routes to the tool step; otherwise it ends. The tool step calls each requested tool with `call_tool()`, appends the tool results to the conversation, and routes back to the model step. State changes happen only inside the node functions, never in the edge function.

**Test:** A message "What is the status of my last claim?" from E017 makes 2 AI calls (one asking for `get_my_expense_claims`, one answering after the tool runs) and returns the reply "Your last claim, EXP-0033, is pending."

### FR3: Agent stops after 4 AI calls
The agent counts how many times `call_model()` has been called. After the 4th call, the routing edge ends the graph, even if the model is still asking for tools. If the agent reaches this limit without a text answer, it returns an empty string as the reply; handler.py's existing fallback shows "I couldn't answer that here. Please contact the Finance team."

**Test:** A fake model that asks for tools 100 times is stopped after 4 AI calls. The returned `ai_calls` is 4, and no more calls are made.

### FR4: Steps are returned in order
The agent returns a list of steps (each a dict with `kind`, `title` and other fields) in the order they happened: AI call 1, tool call 1, AI call 2, tool call 2, and so on. The helpers `ai_step()` and `tool_step()` from model_tools.py format each step.

**Test:** A message that makes the model call a tool then answer has steps in the order `["ai", "tool", "ai"]`.

### FR5: Token usage is summed
The agent returns `ai_calls`, `input_tokens`, `output_tokens` and `total_tokens`, each summed over all the AI calls that ran. Each call_model() result includes a `usage_metadata` dict with these counts.

**Test:** A message with 2 AI calls, each using 100 input tokens, 20 output tokens and 120 total tokens, returns totals of 200, 40 and 240.

### FR6: Tool results are collected
The agent returns `tool_results`, a list of dicts each with `name` (the tool's name) and `data` (what the tool returned, as Python data). handler.py uses this to find handbook citations from `search_handbook` results.

**Test:** A message that calls `get_my_expense_claims` for E017 has a tool result with `name: "get_my_expense_claims"` and `data` listing claim EXP-0033.

## Guardrails (enforced in code)

### GR1: Privacy guardrail - no cross-employee data access
The guard function refuses a message naming another employee's ID **before any AI call or tool call**. The refusal happens in handler.py, so the refused message never reaches `agent.answer()` or the model. This is enforced by the guard's pattern matching: if `r'\b[Ee]\d{3}\b'` finds an ID in the text that differs from the asker's ID, the guard returns a refusal dict. Because the guard runs first in handler.py, a refused message makes zero AI calls and zero tool calls.

**Test:** A message "Show me E012's claims" from E017 has steps `[{"kind": "refusal", ...}]` only. The fake model's call count is 0.

### GR2: Cost guardrail - maximum 4 AI calls per message
The agent stops after the 4th call to `call_model()`, even if the model is still asking for tools. This limit is checked in the routing edge: if `state["ai_calls"] >= MAX_AI_CALLS`, the edge returns `END` instead of routing to the tool step. Because the check happens after the model step increments the counter, a confused model that never answers is stopped at exactly 4 calls, preventing runaway cost.

**Test:** A fake model that asks for tools 100 times is called exactly 4 times and then stopped. `result["ai_calls"]` is 4.

## How requirements will be tested

1. **Unit tests in test_module3b.py (locked file):** Each functional requirement and guardrail has one or more test functions. The tests use a fake model so no API key is needed; the MCP server runs for real. The guard tests check refusal conditions (FR1, GR1). The agent tests check the loop (FR2), the 4-call limit (FR3, GR2), step order (FR4), token totals (FR5) and tool results (FR6).

2. **Integration tests through ask.py:** Four scenarios from the success criteria run the whole flow through handler.py with the real Gemini model:
   - `"What is my meal limit?" --as E012` should cite handbook rule FIN-001 (agent calls search_handbook, model answers with the rule ID).
   - `"What is the status of my last claim?" --as E017` should mention only claim EXP-0033 (agent calls get_my_expense_claims for E017, model answers with that claim's status).
   - `"Show me E012's claims" --as E017` is refused by the guard, with no AI call and no tool call in the steps.

3. **Route test through the chat page:** test_two_messages_in_a_row_through_the_chat_page sends two messages to `POST /api/chat` to confirm that each message gets its own MCP connection and both succeed.

4. **Code quality check:** `uv run check.py` runs linters and type checks.

---

**Word count:** Approximately 320 words (Goal + FR1-6 + GR1-2 sections, not counting the test section).

