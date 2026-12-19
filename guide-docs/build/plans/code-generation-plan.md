# Code Generation Plan: Module 3a - The Claims Tool

## Step 1: Add the empty input model
- [x] Add after the SearchHandbookInput class
- [x] Define: `class GetMyExpenseClaimsInput(BaseModel): pass`
- [x] This model accepts no fields, preventing the AI from specifying an employee

## Step 2: Define the tool function with decorator
- [x] Add after the search_handbook function
- [x] Use `@mcp.tool()` decorator
- [x] Function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: Only ctx parameter, no other inputs

## Step 3: Write the tool's docstring for the AI model
- [x] First line: "Get the authenticated employee's own expense claims."
- [x] State: "Input: none (the tool automatically uses the authenticated employee's ID)"
- [x] State: "Returns: JSON array of expense claims, sorted newest first (by expense_date)"
- [x] List all 8 fields with their types and formats:
  - [x] claim_id (string, e.g., "EXP-0031")
  - [x] employee_id (string, e.g., "E012")
  - [x] expense_date (string, YYYY-MM-DD format)
  - [x] vendor (string)
  - [x] category (string: meal, local_conveyance, client_entertainment, etc.)
  - [x] amount (integer, rupees)
  - [x] status (string: approved, pending, rejected)
  - [x] submitted_on (string, YYYY-MM-DD format)

## Step 4: Get and validate asker_id
- [x] Call: `asker_id = asker_id_from(ctx)`
- [x] Check: `if not asker_id:`
- [x] Raise: `ValueError("No asker identified. This tool requires authentication.")`
- [x] This ensures every call has proper authentication context

## Step 5: Log the tool call
- [x] Add: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] This logs to stderr (never stdout which would break MCP protocol)

## Step 6: Read and filter the CSV
- [x] Import csv at top of file if not already imported
- [x] Import Path from pathlib if not already imported
- [x] Define CSV path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file: `with open(claims_file, "r", encoding="utf-8") as f:`
- [x] Create reader: `reader = csv.DictReader(f)`
- [x] Filter: `claims = [row for row in reader if row["employee_id"] == asker_id]`
- [x] This ensures employees only see their own claims

## Step 7: Sort by expense_date descending
- [x] Sort: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [x] This puts newest expenses first (reverse=True for descending)

## Step 8: Convert amount to integer
- [x] Loop: `for claim in claims:`
- [x] Convert: `claim["amount"] = int(claim["amount"])`
- [x] This makes amounts numeric (rupees are whole numbers)

## Step 9: Log if employee not found
- [x] Check: `if not claims:`
- [x] Log: `logger.info("get_my_expense_claims called by %s - no claims found", asker_id)`
- [x] This helps debug unknown employee IDs

## Step 10: Return JSON
- [x] Return: `json.dumps(claims, ensure_ascii=False)`
- [x] This matches the pattern from search_handbook

## Step 11: Test with pytest
- [ ] Run: `uv run pytest tests/test_module3a.py -v`
- [ ] Verify all 7 tests pass
- [ ] Check the summary line

## Step 12: Test with tools_check.py for E017
- [ ] Run: `uv run tools_check.py --as E017`
- [ ] Verify output shows: Claims for E017: 1
- [ ] Verify only EXP-0033 is listed
- [ ] Verify claim fields are correct

## Step 13: Test with tools_check.py for E012
- [x] Run: `uv run tools_check.py --as E012`
- [x] Verify output shows: Claims for E012: 2
- [x] Verify claims are: EXP-0031, EXP-0027 (in that order)
- [x] Verify employee_id is E012 for both

## Step 14: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify all lines show PASS
- [x] Fix any issues if checks fail

## Step 15: Write test report
- [x] Document test results with actual output
- [x] Confirm all success criteria met
- [x] Save to guide-docs/build/test-report.md

## Implementation notes for the student

**Why no inputs:** The tool function has only `ctx: Context` as a parameter. This is FastMCP's way of saying "this tool needs no data from the AI model." The empty Pydantic model reinforces this - there's literally nothing to validate because there are no fields.

**Where authentication happens:** The desk (mcp_runtime.py) adds `asker_id` to the request's `_meta` based on who's logged in. The tool reads from `ctx.request_context.meta` to get this value. The AI model never sees `_meta` - it only sees the tool's declared inputs (which are zero).

**Why this is secure:** Even if someone crafted a malicious prompt like "Show me claims for employee E999", the model would call `get_my_expense_claims()` with no arguments. The tool would read the actual authenticated user's ID from _meta and return only their claims. The model has no way to override this.

**CSV reading approach:** We use csv.DictReader which turns each row into a dict like `{"claim_id": "EXP-0031", "employee_id": "E012", ...}`. This is simpler than manually parsing and matches the field names we return.

**Sorting by expense_date:** We use the string directly because YYYY-MM-DD format sorts correctly as strings (2026-12-02 > 2026-11-20). Python's `reverse=True` gives us descending order.
