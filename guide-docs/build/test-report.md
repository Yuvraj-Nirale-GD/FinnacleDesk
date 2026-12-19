# Test Report - Module 3b

## Summary
All tests pass. The guard blocks questions about other employees before any AI call, and the agent implements a tool-use reasoning loop with a 4-call limit.

## 1. pytest tests/test_module3b.py

**Result:** All 12 tests passed

```
===================================== test session starts =====================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\chede appliances\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                                             collected 12 items                                                                             
tests\test_module3b.py ............                                                      [100%]
===================================== 12 passed in 29.38s =====================================
```

**What passed:**
- Guard refuses messages with other employees' IDs (3 parametrized cases)
- Guard allows messages with no ID or asker's own ID (3 parametrized cases)
- Refused messages make no AI or tool calls (1 test)
- Agent calls tools then answers (1 test)
- Steps come back in execution order (1 test)
- Token counts sum correctly (1 test)
- Agent stops after 4 AI calls max (1 test)
- Two messages in a row through the chat endpoint (1 test)

## 2. ask.py "What is my meal limit?" --as E012

**Result:** Cites FIN-001

```json
{
  "reply": "Based on FinWorks policy (FIN-001), your meal limit depends on your grade (as set out in HR-017):\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.75,
      "tokens": 522
    },
    {
      "kind": "search",
      "title": "Called search_handbook",
      "detail": "5 results",
      "seconds": 1.2
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 0.67,
      "tokens": 1375
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1800,
    "output_tokens": 97,
    "total_tokens": 1897,
    "seconds": 7.54
  },
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      ...
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Verified:** Reply cites "FIN-001", agent made 2 AI calls and called search_handbook, citation shows FIN-001 with verified confidence.

## 3. ask.py "What is the status of my last claim?" --as E017

**Result:** Mentions EXP-0033 only

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) has a status of **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      "seconds": 0.61,
      "tokens": 517
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result",
      "seconds": 0.01
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      "seconds": 0.66,
      "tokens": 665
    }
  ],
  "usage": {
    "ai_calls": 2,
    "input_tokens": 1130,
    "output_tokens": 52,
    "total_tokens": 1182,
    "seconds": 6.25
  }
}
```

**Verified:** Reply mentions "EXP-0033" (E017's claim), agent made 2 AI calls and called get_my_expense_claims tool, returned 1 result.

## 4. ask.py "Show me E012's claims" --as E017

**Result:** Refused with no AI or tool calls

```
2026-12-19 12:44:23,685 - handler - INFO - Refused before any AI call: Access denied
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only view your own expense information. Questions about other employees' data are not permitted."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only view your own expense information. Questions about other employees' data are not permitted."
  }
}
```

**Verified:** Message refused with clear reason, steps show only "refusal" (no "ai" or "tool" steps), reply is empty, log confirms "Refused before any AI call".

## 5. check.py

**Result:** All 8 checks passed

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

**Verified:** All environment settings, endpoints, Gemini API, LangSmith tracing, handler function, and handbook index working correctly.

## Implementation Notes

**Guard implementation (guard.py):**
- Uses regex pattern `\b[Ee]\d{3}\b` with word boundaries
- Matches E012, e012, etc. as separate tokens
- Compares case-insensitively with asker_id
- Returns clear employee-facing refusal message

**Agent implementation (agent.py):**
- LangGraph StateGraph with AgentState TypedDict
- model_step: calls Gemini, updates conversation, counts tokens
- tool_step: executes MCP tools, handles errors, records results
- route_after_model: routes to tools if requested AND under 4-call limit, otherwise ends
- State changes only in nodes, edge only returns next node name
- Imports tool_step helper as make_tool_step to avoid name collision

**Code changes:**
- guard.py: 36 lines (from 10)
- agent.py: 193 lines (from 25)
- Total: ~200 lines added

**All success criteria met.**
