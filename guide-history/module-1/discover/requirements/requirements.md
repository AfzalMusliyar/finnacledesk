# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send questions to Gemini's API and return answers with accurate token counts. The function must retry when Gemini is overloaded and report the real token usage that LangSmith uses to calculate cost.

## Functional Requirements

### FR1: Send question to Gemini
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model, contents, and config are passed correctly.

### FR2: Return the answer with real token counts
Extract the response text and token counts from Gemini's response object:
- `reply`: the text from `response.text` (empty string if none)
- `usage_metadata`: a dict with `input_tokens` (from `response.usage_metadata.prompt_token_count`), `output_tokens` (from `candidates_token_count`), and `total_tokens` (from `total_token_count`)

**Test:** `test_it_returns_the_answer` checks the reply text; `test_it_returns_the_real_token_counts` verifies all three token counts match what Gemini reported.

### FR3: Measure and return call duration
Track the total time from start to finish, including all retry attempts, and return it as `duration` in seconds.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR4: Retry on failure
If the call raises any exception, retry up to 3 attempts total, waiting exponentially longer between attempts (1 second, then 2 seconds). Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry; `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before giving up.

### FR5: Raise GeminiAPIError after all retries fail
If all 3 attempts fail, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

**Test:** `test_it_gives_up_after_three_attempts` verifies `GeminiAPIError` is raised after 3 failed attempts.

## Guardrails

### G1: API key security
The key is read from `.env` via `os.getenv("GEMINI_API_KEY")` only. The function never prints, logs, or writes the key to any file.

**How enforced:** Use `os.getenv()` to read the key; pass it directly to the client constructor without storing or printing it. The finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza..."` to verify no keys are staged.

### G2: Accurate token reporting
Token counts come directly from `response.usage_metadata`. Never estimate, calculate, or hardcode token counts, as LangSmith relies on these numbers to report cost.

**How enforced:** Read the three counts (`prompt_token_count`, `candidates_token_count`, `total_token_count`) from the response object and return them in the dict. The test `test_it_returns_the_real_token_counts` verifies the exact counts match what Gemini returned.

### G3: Preserve LangSmith tracing
The `@traceable` decorator line above `call_gemini()` must remain unchanged so LangSmith records each call with its model, tokens, and cost.

**How enforced:** Do not modify or remove the existing `@traceable(...)` line. Only fill in the function body below it.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module1.py` runs 6 tests with a fake Gemini client (no API key needed). All must pass.

2. **Live test with real Gemini:** `uv run ask.py "What is FinnacleDesk?" --as E012` calls the real API and prints the reply with token counts > 0.

3. **Integration check:** `uv run check.py` runs 7 checks including calling `call_gemini()` with the real API and verifying the response structure.

## Success Criteria Summary

- `call_gemini()` sends the question and system instruction to Gemini using the specified SDK calls.
- Returns a dict with `reply`, `usage_metadata` (with real token counts read from the response), and `duration` (total time including retries).
- Retries on any error, up to 3 attempts total with exponential backoff (1s, 2s), then raises `GeminiAPIError` with a short message.
- API key stays in `.env` and is never printed or logged.
- All 6 unit tests pass, `ask.py` returns a real answer with token counts, and `check.py` passes all 7 checks.
