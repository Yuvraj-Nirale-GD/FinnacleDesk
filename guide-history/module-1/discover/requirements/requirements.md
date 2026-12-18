# Requirements - Module 1: The Gemini Call

**Date:** 2026-12-18T12:57:45Z

## Goal

Implement the `call_gemini()` function body to send employee questions to Google's Gemini AI model and return answers with accurate token counts for cost tracking. The function must handle transient failures with automatic retries to ensure FinnacleDesk remains reliable even when Gemini is temporarily overloaded.

## Functional Requirements

### FR1: AI Response Generation
**What:** Send a text message and system instruction to Gemini and return the AI's reply.

**How:** 
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the given constant)
  - `contents=message_text` (the employee's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (FinnacleDesk's behavior instructions)
- Extract the reply text from `response.text`
- Return empty string `""` if the response has no text

**Test:** `test_it_returns_the_answer()` and `test_it_sends_the_question_and_the_instruction()` verify the reply is returned and parameters are sent correctly.

### FR2: Accurate Token Tracking
**What:** Read and return the real token counts that Gemini charges for each call.

**How:**
- Extract from `response.usage_metadata`:
  - `prompt_token_count` → returned as `input_tokens`
  - `candidates_token_count` → returned as `output_tokens`
  - `total_token_count` → returned as `total_tokens`
- Never estimate or calculate these values; always read them from Gemini's response

**Why:** LangSmith uses these numbers to calculate the cost of each call, so they must be accurate.

**Test:** `test_it_returns_the_real_token_counts()` verifies the exact counts from the response are returned.

### FR3: Automatic Retry with Backoff
**What:** When a Gemini call fails (overloaded server, network issue, any exception), automatically retry with increasing wait times.

**How:**
- Use tenacity's `@retry` decorator with:
  - `stop_after_attempt(3)` - maximum 3 attempts total
  - `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s max
- Retry on all exceptions from the Gemini API
- After 3 failed attempts, raise `GeminiAPIError` with message "Gemini API failed after 3 attempts"

**Why:** Service desks must be reliable. Transient overload errors (503) are common with AI APIs; retrying automatically prevents employees from seeing errors during brief outages.

**Test:** `test_a_failure_is_retried()` verifies one failure is retried, and `test_it_gives_up_after_three_attempts()` verifies we stop after 3 attempts.

### FR4: Call Duration Measurement
**What:** Report how long the employee waited for an answer, including all retries.

**How:**
- Measure time from the start of the first attempt to the end of the successful response
- Return as `duration` in seconds (float)
- Include all retry wait times in the measurement

**Why:** Operations teams need to know real response times to monitor service quality.

**Test:** `test_it_reports_how_long_the_call_took()` verifies a numeric duration is returned.

### FR5: Logging for Observability
**What:** Log retry attempts to help support staff diagnose slowness.

**How:**
- Log at INFO level when a retry occurs (tenacity can do this via `before_sleep` callback or `retry_error_callback`)
- Use the existing logger already configured in the file
- Logs go to console (terminal) via the existing `basicConfig` and don't persist to files

**Why:** When the desk is slow, support needs to see whether retries are happening or if Gemini itself is slow.

**Test:** Manual observation during development; not explicitly tested by the locked test file.

## Guardrails

### G1: API Key Security
**Must never:** Print, log, or write the `GEMINI_API_KEY` to any file.

**How enforced:**
- Key is read from `.env` using `os.getenv()` only
- Key is passed directly to `genai.Client()` without storing in variables or logging
- The finish checklist includes a key check that scans staged files for leaked keys

**Test:** Manual check at Finish stage using grep pattern on staged files.

### G2: Preserve Existing Infrastructure
**Must never:** Modify the given parts of `gemini_client.py` (imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable` decorator).

**How enforced:**
- Only the function body between the docstring and the `raise NotImplementedError()` line changes
- Code review against checklist requirement

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies `MODEL_NAME` is used; manual review verifies `@traceable` remains.

### G3: Locked Test Compatibility
**Must never:** Change `tests/test_module1.py` or the locked files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`).

**How enforced:**
- Checklist verification at execution plan and finish stages
- Tests must pass without modification

**Test:** `uv run pytest tests/test_module1.py` passes without changing the test file.

## Out of Scope

- Multi-turn conversation history (Module 3)
- Image attachment support (future module)
- Streaming responses
- Alternative AI models
- Custom retry strategies beyond the specified exponential backoff
- File-based logging configuration (existing console logging is sufficient)

## Success Criteria Summary

The module is complete when:

1. ✅ `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. ✅ `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts > 0
3. ✅ `uv run check.py` - all checks pass
4. ✅ Staged files contain no leaked API keys
