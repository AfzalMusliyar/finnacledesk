# Requirements Verification Questions - Module 1

## Question 1: Error handling on empty response
When Gemini returns a response but with no text (empty string), should we:

**A. Return the empty string as-is** (recommended)
**B. Raise GeminiAPIError**
**C. Return a default message like "No response"**
**D. Retry the call**
**Other (please describe):**

**Recommendation:** A - Return empty string as-is. The handler can decide how to present this to the user. The test expects us to return whatever Gemini gives us.

[Answer]:A

---

## Question 2: Retry logic - which errors to retry
Should we retry on:

**A. All exceptions during the API call** (recommended)
**B. Only specific HTTP errors (503, 429, 500)**
**C. Only exceptions with certain messages**
**D. Other (please describe):**

**Recommendation:** A - Retry on all exceptions. The tests use generic `RuntimeError` to simulate failures, suggesting we should catch broadly. Any genuine error (network, overload, etc.) deserves a retry.

[Answer]:A,Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 3: Duration measurement
The duration returned should include:

**A. Only the successful call time**
**B. Total time including all retry attempts** (recommended)
**C. Average time across attempts**
**D. Other (please describe):**

**Recommendation:** B - Total time including retries. This tells the user the real wait they experienced and helps monitor performance issues.

[Answer]:B

---

## Question 4: GeminiAPIError message
When all retries fail, the GeminiAPIError message should be:

**A. The original error message from the last attempt**
**B. A generic message: "Gemini API unavailable after 3 attempts"** (recommended)
**C. A detailed message listing all attempts**
**D. Other (please describe):**

**Recommendation:** B - Generic message. The rule says "raise GeminiAPIError with a short message", and the handler presents a friendly version anyway. Keep it simple.

[Answer]:B

---

## Question 5: Should each retry be logged? 
Suggested answer: "No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings."

## Assumptions

1. **Gemini SDK usage**: The response object has `.text` for the answer and `.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count`. (Verified from test expectations.)

2. **Retry decorator placement**: We'll apply tenacity's `@retry` decorator to a helper function that makes the actual call, so the outer function can track total duration across retries.

3. **System instruction format**: The `GenerateContentConfig(system_instruction=...)` accepts a plain string, not a structured object.

4. **No streaming**: We use synchronous `generate_content()`, not streaming, as the tests expect a single response object.

5. **Model name**: `MODEL_NAME = "gemini-3.5-flash-lite"` as given in `gemini_client.py`.
