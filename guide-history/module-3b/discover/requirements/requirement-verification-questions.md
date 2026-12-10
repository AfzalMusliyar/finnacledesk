# Requirements verification questions

## Question 1: Staff ID matching strictness
When checking for staff IDs in the message text, how strict should the pattern be?

A. Only match exact format `E` followed by exactly 3 digits (E012), case-insensitive ✓ **Recommended**
B. Allow any number of digits after E (E12, E0012, E12345)
C. Allow variations like EMP012, ID-E012
D. Other (please describe)

**Why A:** The task and test examples all use the three-digit format E012 or e012. This is the clearest, least likely to have false positives.

[Answer]:A

---

## Question 2: Refusal message wording
What should the guard say when refusing a request about another employee's data?

A. "You cannot view another employee's information." ✓ **Recommended**
B. "Access denied: insufficient permissions."
C. "For privacy reasons, you can only view your own expense claims."
D. Other (please describe)

**Why A:** Short, clear, and appropriate for the help desk tone. The word "information" covers claims and other data.

[Answer]:A

---

## Question 3: Edge routing after the tool step
After the tool step runs, should the edge always route back to the model step?

A. Yes, always go back to the model after tools run ✓ **Recommended**
B. No, check if MAX_AI_CALLS is reached first and end if so
C. Other (please describe)

**Why A:** The model step will handle the MAX_AI_CALLS limit and decide whether to answer or stop. Keeps the routing logic simple: tool step always routes to model, model step decides whether to call tools, answer, or stop.

[Answer]:A

---

## Question 4: What happens if the agent reaches MAX_AI_CALLS without a text answer?
Should the agent return an empty reply or a fallback message?

A. Return empty string "" as the reply ✓ **Recommended**
B. Return a message like "I ran into difficulties. Please contact Finance."
C. Other (please describe)

**Why A:** The test checks `result["reply"]` and handler.py already has fallback logic: if `result.get("reply")` is empty, it shows `FINANCE_TEAM_REPLY`. Returning "" lets handler.py's existing code work.

[Answer]:A

---

## Question 5: LangGraph state structure
What fields should the state TypedDict have?

A. Only the minimum: conversation (list of Contents), ai_calls (int), steps, usage, tool_results ✓ **Recommended**
B. Add extra fields for debugging or future features
C. Other (please describe)

**Why A:** The return dict from `answer()` needs reply, steps, ai_calls, tokens and tool_results. The state needs conversation (to pass to call_model), ai_calls (to count calls), steps, usage totals and tool_results. Keep it simple.

[Answer]:A

---

## Question 6: When the model asks for multiple tools in one call
Should the tool step call all of them, or only the first one?

A. Call all tools the model requested in that turn ✓ **Recommended**
B. Call only the first tool
C. Other (please describe)

**Why A:** Gemini 3 can ask for multiple tools in one message. The tool_reply() helper takes a list of (call, result) pairs, so it expects all of them. Calling all tools makes the agent more efficient.

[Answer]:A

---

## Assumptions

1. **LangGraph version:** `langgraph==1.2.16` is already pinned in pyproject.toml and working. I will use it as is.

2. **State changes in edges:** Per the task rules and the test comment, I will only read state in the edge function, never modify it. All state updates happen in the node functions (model_step and tool_step).

3. **The conversation list:** The state will hold a list of `google.genai.types.Content` objects, starting with the user's message, then each model reply (from call_model's returned `content`), then each tool reply (from tool_reply()).

4. **Gemini's Content objects:** call_model() returns a `content` field that must be appended to the conversation unchanged, as model_tools.py's docstring says: "Gemini 3 needs its own reply passed back unchanged in the next call."

5. **Tool step timing:** Each tool call will be timed individually using `time.time()`, as model_tools.py's tool_step() expects a `seconds` parameter.

6. **The guard's pattern:** Staff IDs are `E` or `e` followed by exactly 3 digits, extracted with a regex like `r'\b[Ee]\d{3}\b'`.

