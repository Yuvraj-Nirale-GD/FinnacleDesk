# Execution Plan - Module 1: The Gemini Call

**Date:** 2026-12-18T13:01:45Z

## Overview

This module has one deliverable: fill the body of `call_gemini()` in `gemini_client.py`. No other files change.

## Files to Change

### 1. `gemini_client.py` - Add the function body

**Location:** Line 38, inside `call_gemini()` function

**Current state:** Contains only `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Changes:**
- Replace the `NotImplementedError` line with the implementation
- Keep everything else unchanged (imports, MODEL_NAME, GeminiAPIError class, @traceable decorator)

**Implementation approach:**
1. Create a helper function decorated with `@retry` from tenacity for the retry logic
2. Measure total duration with `time.time()` before and after the helper call
3. Call the helper function which creates the Gemini client and makes the API call
4. Extract reply text, handling empty responses by returning `""`
5. Extract token counts from `usage_metadata`
6. Return dict with `reply`, `usage_metadata` dict, and `duration`

**Why this approach:** 
- Separating the retryable API call into a helper function keeps duration measurement accurate (includes retry waits)
- The `@retry` decorator handles all retry logic cleanly without manual loops
- Extracting text with a fallback to `""` handles empty responses per the docstring

## Files That Won't Change

**Given files (locked):**
- `main.py` - FastAPI server and routes
- `handler.py` - Message handler that calls `call_gemini()`
- `ask.py` - CLI testing tool
- `check.py` - Setup verification script
- `ui/` - Chat page frontend
- `tests/test_module1.py` - Locked test file
- `tests/conftest.py` - Test configuration
- `.env` - Environment variables (API keys)
- `pyproject.toml` - Dependencies (keeping versions as-is)

## Tests to Write

**No new test files needed.** The locked `tests/test_module1.py` provides complete coverage:
- ✅ Returns the answer text
- ✅ Returns real token counts from response
- ✅ Sends question and system instruction correctly
- ✅ Reports call duration
- ✅ Retries failed calls
- ✅ Gives up after 3 attempts
- ✅ Live test with real Gemini (skipped unless RUN_LIVE=1)

## Verification Steps

After implementation:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass, live test skipped
   - Verifies retry logic, token extraction, error handling

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON response with reply text and usage showing real token counts > 0
   - Verifies end-to-end integration with real Gemini API

3. **Full check:** `uv run check.py`
   - Expected: All 7 checks pass
   - Verifies .env setup, endpoints, Gemini API, handler, LangSmith tracing

4. **Key security check:** (at Finish stage)
   - `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`
   - Expected: No output (no leaked keys)

## What We Won't Do

As per the requirements "Out of Scope" section:
- ❌ Multi-turn conversation history (Module 3)
- ❌ Image attachment support (future module)
- ❌ Streaming responses
- ❌ Alternative AI models
- ❌ Custom retry strategies beyond exponential backoff
- ❌ File-based logging configuration
- ❌ Modifying any files other than `gemini_client.py` body

## Estimation

**Complexity:** Low - Single function implementation with standard libraries

**Work units:** 1 unit
- Implement `call_gemini()` function body (~30-40 lines)

**Risk areas:**
- Correct usage_metadata field names (verify: prompt_token_count vs input_tokens)
- Tenacity retry configuration syntax
- Empty response handling

**Mitigation:** Follow docstring exactly, verify against test expectations
