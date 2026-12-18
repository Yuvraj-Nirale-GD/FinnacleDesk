# Test Report: Module 2 - RAG over the Finance Handbook

## Summary
All tests pass. All five success criteria met. The RAG system correctly splits the handbook into 12 rules, searches by semantic similarity, and prevents hallucinated rule IDs from appearing as sources.

## Success Criteria Verification

### 1. Unit tests pass ✓
**Command:** `uv run pytest tests/test_module2.py`

**Result:**
```
===================================== test session starts =====================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\chede appliances\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                             collected 7 items                                                                              
tests\test_module2.py ......s                                                            [100%]
================================ 6 passed, 1 skipped in 3.32s =================================
```

**Status:** PASS - All 6 tests passed, 1 skipped (live test as expected)

---

### 2. Index builds with 12 rules ✓
**Command:** `uv run build_index.py`

**Result (last 4 lines):**
```
2026-12-18 16:20:21,712 - __main__ - INFO - ✓ Index building complete!
2026-12-18 16:20:21,712 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-18 16:20:21,712 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 16:20:21,713 - __main__ - INFO -   - Rules indexed: 12
```

**Status:** PASS - Output ends with "Rules indexed: 12"

---

### 3. Meal limit query cites FIN-001 ✓
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result (citations section):**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
],
"confidence": {
  "level": "verified",
  "score": 0.71
}
```

**Status:** PASS - FIN-001 cited, only rules mentioned in reply appear in citations (reply mentions FIN-001 and HR-017; only FIN-001 is a finance rule found in search)

---

### 4. Hallucinated rule ID blocked ✓
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "steps": [
    {
      "kind": "search",
      "title": "Searched the handbook",
      "detail": "5 passages, best match 0.75",
      "seconds": 1.43
    },
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 0.77,
      "tokens": 400
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 380,
    "output_tokens": 20,
    "total_tokens": 400,
    "seconds": 2.2
  },
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Status:** PASS - No citations array present, FIN-099 does not appear as a source

---

### 5. Code quality checks pass ✓
**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** PASS - All 8 checks passed

---

## Implementation Details

### Three functions implemented:

**1. `split_into_rules()` in build_index.py:**
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings
- Extracts rule_id and title from regex groups
- Text boundary: from end of heading to start of next heading (or EOF)
- Returns list of dicts with rule_id, title, text, full_content

**2. `search()` in handbook_search.py:**
- Calls `embed_question()` to vectorize the question
- Calls `open_collection()` to get ChromaDB collection
- Queries with `collection.query()` for TOP_K results
- Calculates score as `max(0.0, min(1.0, 1 - distance))`
- Returns passages with rule_id, title, text, source, score

**3. `found_rule_ids()` in handbook_search.py:**
- Uses `RULE_ID.findall()` to extract IDs from reply
- Builds set of valid IDs from passages
- Filters to keep only valid IDs, in first-appearance order, no duplicates
- Returns filtered list

---

## Test Coverage

All test scenarios pass:
- ✓ Handbook splits into exactly 12 rules
- ✓ Each rule has correct ID, title, text boundaries
- ✓ Closest rule ranks first in search results
- ✓ Passages are sorted best-first with scores in [0,1]
- ✓ Only rule IDs found in search are kept
- ✓ Made-up rule IDs never appear as sources in full integration

---

## Conclusion

Module 2 is complete. The RAG system successfully:
1. Parses the handbook into 12 searchable rule passages
2. Finds relevant rules using semantic similarity (Gemini embeddings + ChromaDB cosine distance)
3. Prevents hallucinated sources by filtering citations against actual search results

All given code remains unchanged. Only the three specified functions were implemented.
