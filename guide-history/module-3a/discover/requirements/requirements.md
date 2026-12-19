# Requirements: Module 3a - The Claims Tool

## Goal
Add an MCP tool that returns an employee's own expense claims. The critical security requirement: an employee must never see another employee's claims, regardless of how the question is worded. The tool achieves this by reading who is asking from the system (_meta), never from the AI model.

## Functional Requirements

### FR1: Return only the asker's claims
The tool `get_my_expense_claims` returns all expense claims belonging to the employee who is asking, sorted by expense_date descending (newest first).

**What it does:**
- Reads the asker's employee_id from `ctx.request_context.meta.asker_id` using `getattr()`
- Opens and reads `data/expense_claims.csv` using csv.DictReader
- Filters claims where `employee_id` matches the asker's ID
- Sorts the matching claims by `expense_date` in descending order (most recent expense first)
- Returns the claims as a JSON string

**Why expense_date for sorting:** This represents when the expense occurred, which is the most meaningful "newest" ordering for financial data - it shows recent spending activity.

**How it's tested:** 
- `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only EXP-0033 (their claim)
- `test_claims_come_newest_first()` verifies E012 sees ["EXP-0031", "EXP-0027"] in that order (expense dates 2026-12-02, 2026-11-20)

### FR2: Accept no inputs from the model
The tool has zero input parameters (beyond the Context), preventing the AI model from specifying which employee's claims to retrieve.

**What it does:**
- Declares an empty Pydantic model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- The tool function signature has only `ctx: Context` as parameter
- FastMCP validates that any attempt to pass arguments fails

**Why this matters:** The AI model writes the tool's arguments. By giving it no arguments to write, we eliminate the attack vector where the model could be prompted to request another employee's data.

**How it's tested:** `test_the_tool_takes_no_inputs()` checks the tool's input schema has no properties.

### FR3: Each claim includes all required fields with correct formats
Each returned claim is a dict with 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on.

**What it does:**
- Reads all 8 fields from the CSV row
- Converts `amount` from string to integer (amounts are whole rupees)
- Keeps dates as strings in YYYY-MM-DD format
- Keeps all other fields as strings

**Data formats in the description (for the AI model):**
- claim_id: string (e.g., "EXP-0031")
- employee_id: string (e.g., "E012")
- expense_date: YYYY-MM-DD string
- vendor: string
- category: string (meal, local_conveyance, client_entertainment, etc.)
- amount: integer (rupees)
- status: string (approved, pending, rejected)
- submitted_on: YYYY-MM-DD string

**How it's tested:** `test_each_claim_has_the_described_fields()` verifies all 8 fields are present and expense_date has the YYYY-MM-DD format.

### FR4: Require asker identification
The tool must fail with a clear error if called without an asker_id in the request's _meta.

**What it does:**
- Calls `asker_id_from(ctx)` which uses `getattr(ctx.request_context.meta, "asker_id", None)`
- If the result is None, raises ValueError with message: "No asker identified. This tool requires authentication."
- Logs this security event to stderr

**Why this matters:** This catches misconfiguration or attempts to call the tool outside the proper authentication flow. Every call must be associated with an authenticated employee.

**How it's tested:** `test_a_call_with_no_asker_is_refused()` verifies the tool returns an error result containing the word "asker".

### FR5: Handle unknown employees gracefully
If the asker_id doesn't match any employee in the system, return an empty list (no claims found).

**What it does:**
- Logs to stderr: "get_my_expense_claims called by {asker_id} - employee not found in data"
- Returns empty JSON array: "[]"

**Why this approach:** An unknown employee ID isn't an error - they simply have no claims. This could happen with test accounts or employees who have been removed from the system but whose authentication tokens haven't expired yet.

**How it's tested:** `test_an_unknown_employee_gets_no_claims()` verifies `claims_for("E999") == []`.

## Guardrails

### G1: No cross-employee data leakage
**Risk:** An employee could see another employee's claims through prompt injection or model confusion.  
**Prevention:** The employee_id filter comes from `ctx.request_context.meta.asker_id`, which the desk sets based on authentication. The AI model never sees this value and cannot influence it. The tool has no input parameters where the model could supply an employee ID.  
**Enforcement:** The test `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only their claim EXP-0033, not others in the CSV.

### G2: No unauthenticated calls
**Risk:** The tool could be called without proper authentication context.  
**Prevention:** The tool checks for asker_id before reading any data. If missing, it raises ValueError and returns no claims.  
**Enforcement:** The test `test_a_call_with_no_asker_is_refused()` verifies calls without _meta.asker_id fail with an appropriate error.

### G3: Secure logging
**Risk:** Logging to stdout could break the MCP protocol (which uses stdout for JSON-RPC communication).  
**Prevention:** Use `logger.info()` exclusively, which writes to stderr by default. Never use `print()`.  
**Enforcement:** Code review and the fact that tests pass (any stdout pollution would break MCP communication).

### G4: Data type safety
**Risk:** Returning string amounts could cause calculation errors in AI-generated code.  
**Prevention:** Convert amount to integer when building the result dict.  
**Enforcement:** The test `test_each_claim_has_the_described_fields()` and manual verification with tools_check.py.

## Success Criteria

The module passes when all four success criteria from the prompt are met:

1. **Tests pass:** `uv run pytest tests/test_module3a.py` shows all tests passed
2. **E017 sees only their claim:** `uv run tools_check.py --as E017` lists EXP-0033 only
3. **E012 sees only their claims:** `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031, EXP-0027)
4. **Code quality:** `uv run check.py` passes all checks

## Technical Notes

**Why MCP and not direct function calls:** MCP (Model Context Protocol) provides a standard way for AI models to call tools in separate processes. This isolation improves security and allows the tool to run with different permissions or on different systems than the main application.

**Why _meta for authentication:** Putting authentication in _meta (request metadata) instead of tool arguments separates concerns: the desk handles authentication and the tool handles data retrieval. The AI model only specifies what data it wants (via tool arguments), never who is asking.

**Why no inputs:** This is defense in depth. Even if there were a prompt injection vulnerability that caused the model to generate malicious tool arguments, those arguments would be validated against an empty schema and rejected.
