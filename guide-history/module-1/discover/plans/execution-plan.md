# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill in `call_gemini()` function body
**What changes:** Replace the `raise NotImplementedError(...)` line with the implementation.

**What stays the same:** 
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` exception class
- The `@traceable(...)` decorator line above `call_gemini()`
- The function signature and docstring

**Implementation approach:**
- Create a helper function decorated with `@retry` that makes the actual Gemini API call
- In the main `call_gemini()` function: track start time, call the helper, extract response data, calculate duration
- Return a dict with `reply`, `usage_metadata`, and `duration`

**Why a helper function:** The retry decorator needs to wrap just the API call itself. The outer function measures total duration (including retries) and builds the return dict.

## Files That Will Not Change

- `handler.py` - already calls `call_gemini()` and handles `GeminiAPIError`
- `main.py` - the FastAPI server
- `ask.py` - the CLI tool
- `check.py` - the verification script
- `ui/` - the chat page UI
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependency versions are given

## Tests to Write

No new test files. The existing `tests/test_module1.py` has 6 tests that cover:
- Returning the answer text
- Returning real token counts
- Sending question and system instruction correctly
- Reporting call duration
- Retrying on failure
- Giving up after 3 attempts

One test (`test_live_gemini_answers`) is marked `@pytest.mark.live` and only runs when `RUN_LIVE=1`.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all 6 non-live tests must pass
2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must print reply with token counts > 0
3. **Integration checks:** `uv run check.py` - all 7 checks must pass
4. **Chat endpoint test:** `POST /api/chat` via TestClient - verify reply, steps, and usage fields

## What We Will Not Do

- Change the `@traceable` decorator or its parameters
- Add logging for retries (the decorator already traces calls)
- Modify library versions in `pyproject.toml`
- Add validation for the system_instruction or message_text parameters
- Handle streaming responses (we use synchronous `generate_content()`)
- Add extra error handling beyond the retry logic (let other exceptions bubble up after retries)
- Create additional test files (the existing tests are comprehensive)

## Implementation Summary

**One function to fill:** `call_gemini()` in `gemini_client.py`

**Key implementation details:**
- Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with model, contents, and config
- Apply tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to a helper function
- Extract `response.text` and three token counts from `response.usage_metadata`
- Track total duration with `time.time()` before and after the helper call
- Return dict with `reply`, `usage_metadata`, and `duration`
- Wrap retry attempts in try/except to catch final failure and raise `GeminiAPIError`
