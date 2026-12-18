# Requirements Verification Questions - Module 1

**Date:** 2026-12-18T12:43:36Z

## Question 1: Empty response handling
When Gemini returns a response with no text (empty answer), should `call_gemini()`:

A) Return an empty string `""` for the reply field (recommended - matches the docstring "reply: the answer's text ("" if there is none)")  
B) Raise a `GeminiAPIError`  
C) Return a placeholder message like "No response"  
D) Other (please describe)

**Recommended:** A  
**Reason:** The docstring explicitly says to return `""` if there is no text, and `handler.py` already handles empty replies appropriately.

[Answer]: C

---

## Question 2: Retry behavior scope
Should the retry logic (3 attempts with exponential backoff) apply to:

A) All exceptions from the Gemini API (recommended - most reliable for a production service desk)  
B) Only specific network/transient errors (503, timeout, connection errors)  
C) Only exceptions with "overloaded" or "503" in the message  
D) Other (please describe)

**Recommended:** A  
**Reason:** A service desk needs maximum reliability. Retrying all API errors catches transient issues we might not anticipate.

[Answer]: A

---

## Question 3: Error message content
When all 3 retry attempts fail, the `GeminiAPIError` message should:

A) Include only a generic message like "Gemini API failed after 3 attempts" (recommended - keeps logs clean, handler provides user message)  
B) Include the original exception message from Gemini  
C) Include both the original error and retry count details  
D) Other (please describe)

**Recommended:** A  
**Reason:** `handler.py` already converts `GeminiAPIError` to a friendly user message. A short, consistent error message makes debugging easier.

[Answer]: A

---

## Question 4: Duration measurement
The `duration` field should measure:

A) Total time including all retry attempts (recommended - shows real user wait time)  
B) Only the final successful call's time  
C) Average time across all attempts  
D) Other (please describe)

**Recommended:** A  
**Reason:** This is what matters to the employee using the desk - how long they waited for an answer.

[Answer]: A

---

## Question 5: Tenacity configuration
For the exponential backoff with tenacity, should we use:

A) `wait_exponential(multiplier=1, min=1, max=4)` as suggested in the rules (recommended)  
B) Different wait times (please specify)  
C) Other retry strategy  
D) Other (please describe)

**Recommended:** A  
**Reason:** The module prompt explicitly specifies these values, keeping waits short (1s, 2s, 4s max).

[Answer]: A

---

## Question 6: Logging behavior
Should `call_gemini()` log retry attempts:

A) Yes, log each retry at INFO level to help with debugging (recommended)  
B) Yes, but only at DEBUG level  
C) No, keep it silent - the `@traceable` decorator handles observability  
D) Other (please describe)

**Recommended:** A  
**Reason:** When the desk is slow, support staff need to see if retries are happening. INFO level matches the existing logger setup.

[Answer]: A, but dont make it store for permenant, Make it temporarily.

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The API key is always present:** The code doesn't need to validate that `GEMINI_API_KEY` exists in `.env` - other checks in `check.py` handle that before `call_gemini()` is ever called.

2. **Model name is fixed:** `MODEL_NAME = "gemini-3.5-flash-lite"` is given and shouldn't change.

3. **Response structure is consistent:** Gemini's response will always have a `usage_metadata` attribute with `prompt_token_count`, `candidates_token_count`, and `total_token_count`.

4. **Text extraction is straightforward:** The response's `.text` attribute contains the answer, and may be empty.

5. **Config object format:** The `types.GenerateContentConfig(system_instruction=system_instruction)` format is correct per the rules.

6. **Tenacity decorator vs wrapper:** We'll use tenacity's `@retry` decorator on a helper function, not wrap the entire function, to ensure duration measurement includes retry time.
