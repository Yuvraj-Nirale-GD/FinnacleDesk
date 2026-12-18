# Code Generation Plan - Module 1: The Gemini Call

**Date:** 2026-12-18T13:03:52Z

## Implementation Steps

### Step 1: Create retry-decorated helper function
- [x] Define `_call_with_retry(message_text, system_instruction)` helper function
- [x] Add `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Add `before_sleep` callback to log retry attempts at INFO level

**Why:** Separating the retryable call into a helper keeps duration measurement clean and allows the decorator to handle all retry logic.

### Step 2: Implement Gemini API call in helper
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why:** This is the core API interaction specified in the rules. The helper returns the raw response for the outer function to process.

### Step 3: Implement main call_gemini() function body
- [x] Record start time: `start_time = time.time()`
- [x] Wrap helper call in try/except to catch all exceptions after retries
- [x] On exception after retries, raise `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why:** Duration must include all retry attempts. Catching exceptions after tenacity gives up lets us raise the custom error type that handler.py expects.

### Step 4: Extract response data
- [x] Get reply text: `reply = getattr(response, "text", "")` to safely handle empty responses
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why:** Using `getattr` with default `""` handles empty responses per requirements. The usage_metadata fields are what Gemini provides and what LangSmith expects.

### Step 5: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return dict with three keys:
  - `reply`: the text (string)
  - `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `duration`: seconds as float

**Why:** This matches the docstring's return specification and what handler.py expects. The @traceable decorator will read usage_metadata for LangSmith.

### Step 6: Add logging callback for retries
- [x] Define `log_retry(retry_state)` callback function
- [x] Log at INFO level: attempt number and exception message
- [x] Pass callback to `@retry` decorator as `before_sleep` parameter

**Why:** Requirement FR5 says log retry attempts at INFO level for observability. The before_sleep callback runs before each wait.

## Code Structure

```
def log_retry(retry_state):
    # Log retry attempt
    
@retry(stop=stop_after_attempt(3), 
       wait=wait_exponential(multiplier=1, min=1, max=4),
       before_sleep=log_retry)
def _call_with_retry(message_text, system_instruction):
    # Create client
    # Build config
    # Call API
    # Return response

@traceable(...)  # existing decorator stays
def call_gemini(message_text, system_instruction):
    start_time = time.time()
    try:
        response = _call_with_retry(message_text, system_instruction)
    except Exception:
        raise GeminiAPIError("Gemini API failed after 3 attempts")
    
    # Extract reply and tokens
    # Calculate duration
    # Return dict
```

## Verification Checklist

After implementing all steps:
- [ ] No changes to imports, MODEL_NAME, GeminiAPIError, or @traceable line
- [ ] Only the NotImplementedError line and below was replaced
- [ ] Uses exact API call format from rules: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [ ] Uses exact config format: `types.GenerateContentConfig(system_instruction=system_instruction)`
- [ ] Tenacity config matches rules: `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`
- [ ] Token fields match test expectations: `input_tokens`, `output_tokens`, `total_tokens`
- [ ] Returns empty string `""` for empty responses, not None or placeholder text
- [ ] Duration includes retry waits
- [ ] API key never printed or logged

## Testing Order

1. **Run unit tests first:** `uv run pytest tests/test_module1.py`
   - Tests use fake Gemini, so they don't need real API key
   - Validates retry logic, token extraction, error handling
   
2. **Test with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Requires valid GEMINI_API_KEY in .env
   - Verifies end-to-end with actual Gemini response
   
3. **Full system check:** `uv run check.py`
   - Runs all 7 verification checks
   - Confirms complete integration
