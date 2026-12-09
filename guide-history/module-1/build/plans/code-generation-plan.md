# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-wrapped helper function
- [x] Add a helper function `_make_gemini_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper: create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why this works:** The `@retry` decorator will automatically catch any exception, wait exponentially (1s, then 2s), and retry up to 3 times total. If all attempts fail, it raises the last exception.

### Step 2: Implement the main call_gemini() function body
- [x] Record start time with `start_time = time.time()` **before the first attempt**
- [x] Wrap the helper call in try/except:
  - Try: call `_make_gemini_call(message_text, system_instruction)` to get the response
  - Except: catch `tenacity.RetryError` specifically (raised by tenacity after 3 failed attempts), raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Calculate duration: `duration = time.time() - start_time` **after all attempts complete**

**Why this structure:** The timer in the outer function starts before the first attempt and stops after the helper returns (success) or raises RetryError (all attempts failed). This captures the total time including all retry attempts and the waits between them. Tenacity raises `RetryError` (not the original exception) after exhausting retries, so we must catch that specifically and convert it to `GeminiAPIError`.

### Step 3: Extract response data
- [x] Get reply text: `reply = response.text if response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Build usage_metadata dict: `{"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why check for empty text:** Gemini might return a response object with no text. We return empty string rather than None to match the return type.

### Step 4: Return the result dict
- [x] Return dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": usage_metadata`
  - `"duration": duration`

**Why this structure:** The handler expects this exact structure to display the answer and token counts.

### Step 5: Verify all given code remains unchanged
- [x] Confirm the `@traceable` decorator line above `call_gemini()` was not modified
- [x] Confirm all imports at the top are unchanged
- [x] Confirm `MODEL_NAME` and `GeminiAPIError` are unchanged

## Code Pattern

The implementation follows this pattern:

```python
@traceable(...)  # GIVEN - do not change
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # GIVEN docstring
    
    # Step 1: Helper with retry decorator
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_gemini_call(msg, instr):
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        return client.models.generate_content(
            model=MODEL_NAME,
            contents=msg,
            config=types.GenerateContentConfig(system_instruction=instr)
        )
    
    # Step 2: Track time and call with error handling
    start_time = time.time()  # Before first attempt
    try:
        response = _make_gemini_call(message_text, system_instruction)
    except tenacity.RetryError:  # Raised after 3 failed attempts
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
    duration = time.time() - start_time  # After all attempts (includes retry waits)
    
    # Step 3: Extract data
    reply = response.text if response.text else ""
    usage_metadata = {
        "input_tokens": response.usage_metadata.prompt_token_count,
        "output_tokens": response.usage_metadata.candidates_token_count,
        "total_tokens": response.usage_metadata.total_token_count
    }
    
    # Step 4: Return result
    return {
        "reply": reply,
        "usage_metadata": usage_metadata,
        "duration": duration
    }
```

## Verification After Implementation

After writing the code, run these checks in order:

1. **Unit tests:** `uv run pytest tests/test_module1.py` - expect all 6 non-live tests to pass
2. **Live CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - expect reply with token counts > 0
3. **Full checks:** `uv run check.py` - expect 7/7 PASS
4. **Chat endpoint:** Use TestClient to POST to `/api/chat` - expect reply, steps, and usage fields

Each step's checkbox will be ticked when that step is complete.
