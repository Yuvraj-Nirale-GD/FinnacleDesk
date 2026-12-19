# Test Report: Module 3a - The Claims Tool

## Summary
All tests pass. All four success criteria met. The `get_my_expense_claims` MCP tool successfully returns only the authenticated employee's claims, enforcing security by reading the asker from system metadata rather than AI-controlled arguments.

## Success Criteria Verification

### 1. Unit tests pass ✓
**Command:** `uv run pytest tests/test_module3a.py`

**Result:**
```
===================================== test session starts =====================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\chede appliances\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                             collected 7 items                                                                              
tests\test_module3a.py .......                                                           [100%]
===================================== 7 passed in 32.49s ======================================
```

**Status:** PASS - All 7 tests passed

---

### 2. E017 sees only their claim (EXP-0033) ✓
**Command:** `uv run tools_check.py --as E017`

**Result:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Status:** PASS - E017 sees only EXP-0033, no other employee's claims

---

### 3. E012 sees only their claims ✓
**Command:** `uv run tools_check.py --as E012`

**Result:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Status:** PASS - E012 sees only their 2 claims (EXP-0031, EXP-0027), correctly sorted newest first by expense_date

---

### 4. Code quality checks pass ✓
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

### Tool structure:

**1. Empty input model:**
```python
class GetMyExpenseClaimsInput(BaseModel):
    pass
```
This explicitly declares the tool accepts no inputs, preventing the AI model from specifying which employee's data to retrieve.

**2. Tool function signature:**
```python
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
```
Only the Context parameter - no way for the model to pass employee IDs or other filtering criteria.

**3. Authentication from metadata:**
```python
asker_id = asker_id_from(ctx)
if not asker_id:
    raise ValueError("No asker identified. This tool requires authentication.")
```
Reads who is asking from `ctx.request_context.meta.asker_id`, which the desk sets based on the logged-in user. The AI model never sees or controls this value.

**4. Data filtering:**
```python
claims = [row for row in reader if row["employee_id"] == asker_id]
```
Only returns claims matching the authenticated employee's ID.

**5. Sorting:**
```python
claims.sort(key=lambda c: c["expense_date"], reverse=True)
```
Sorts by expense_date descending (newest first). YYYY-MM-DD format sorts correctly as strings.

**6. Data type conversion:**
```python
for claim in claims:
    claim["amount"] = int(claim["amount"])
```
Converts amounts from strings to integers for the AI model to use in calculations.

---

## Security Properties Verified

### No cross-employee data leakage ✓
- E017 called the tool and received only their claim (EXP-0033)
- E012 called the tool and received only their claims (EXP-0031, EXP-0027)
- The CSV contains claims from other employees (E013, E014, E016) which were correctly filtered out

### No unauthenticated access ✓
- Test `test_a_call_with_no_asker_is_refused()` verifies calls without asker_id fail
- Error message contains the word "asker" to explain the problem

### No input manipulation ✓
- Test `test_the_tool_takes_no_inputs()` confirms the tool's input schema has no properties
- The AI model has no mechanism to specify an employee ID

### Secure logging ✓
- All logging uses `logger.info()` which writes to stderr
- No `print()` statements that would pollute stdout and break MCP protocol
- Tests pass, confirming the MCP server communication works correctly

---

## How the Security Model Works

**Three layers of protection:**

1. **Input validation:** The tool accepts zero inputs via an empty Pydantic model. Even if the AI model tried to pass an employee_id argument, FastMCP would reject it.

2. **Metadata-based authentication:** The employee ID comes from `ctx.request_context.meta`, which the desk (mcp_runtime.py) populates based on who is logged in. The AI model writes tool arguments but never sees or controls the _meta field.

3. **Data filtering:** The tool explicitly filters the CSV data to only rows where `employee_id == asker_id`. This is the actual enforcement point.

**Why this approach:**
- **Defense in depth:** Multiple independent mechanisms enforce the same security property
- **Clear boundary:** Authentication (who is asking) is separated from tool logic (what data to return)
- **No trust in AI:** The model could be prompted to request any data, but it has no mechanism to influence which employee's data is returned

---

## Test Coverage

All test scenarios pass:
- ✓ Tool exists in MCP server
- ✓ Employee sees only their own claims (E017 test)
- ✓ Claims come newest first (E012 test)
- ✓ Each claim has all 8 required fields with correct formats
- ✓ Tool accepts no inputs (schema check)
- ✓ Call without asker fails with appropriate error
- ✓ Unknown employee gets empty list (not an error)

---

## Conclusion

Module 3a is complete. The `get_my_expense_claims` tool successfully:
1. Returns only the authenticated employee's expense claims
2. Sorts them newest first by expense_date
3. Includes all 8 fields with proper data types (amounts as integers)
4. Prevents the AI model from requesting other employees' data
5. Fails gracefully when called without authentication

The security model is robust: even if there were a prompt injection vulnerability that caused the model to generate malicious tool calls, it has no way to access another employee's claims. The employee ID comes from the system (via _meta), not from the AI model.

**Next step (Module 3b):** Build the agent that decides when to call this tool, integrating it into the chat flow.
