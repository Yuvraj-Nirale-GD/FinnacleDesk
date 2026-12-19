# Execution Plan: Module 3a - The Claims Tool

## Overview
Add one MCP tool to the existing server: `get_my_expense_claims`. It reads expense claims from CSV, filters to the authenticated employee's claims only, and returns them as JSON. Security is enforced by reading the asker from system metadata, not from AI-controlled arguments.

## Files to modify

### 1. `finnacle_mcp_server/server.py` - Add the tool
**Current state:** Has `search_handbook` tool; comment marks where Module 3a code goes  
**Change:** Add the `get_my_expense_claims` tool after the comment

**What it does:**
1. Define empty Pydantic input model: `class GetMyExpenseClaimsInput(BaseModel): pass`
2. Define the tool function with `@mcp.tool()` decorator
3. Write comprehensive docstring for the AI model describing:
   - What it returns (employee's own expense claims)
   - That it takes no input
   - Each field's format (dates YYYY-MM-DD, amounts in rupees)
4. Inside the function:
   - Get asker_id using `asker_id_from(ctx)`
   - If None, raise ValueError("No asker identified. This tool requires authentication.")
   - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
   - Open `data/expense_claims.csv` with csv.DictReader
   - Filter rows where `employee_id == asker_id`
   - Sort filtered claims by `expense_date` descending
   - Convert amount field to int for each claim
   - If no claims found (empty list), log "employee not found in data"
   - Return `json.dumps(claims, ensure_ascii=False)`

**Why this approach:** 
- Follows the exact pattern of `search_handbook` for consistency
- Empty input model explicitly shows the tool accepts no parameters
- Reading asker from context (not arguments) is the security boundary
- csv.DictReader is lightweight and appropriate for this dataset size
- Sorting by expense_date gives meaningful "newest" ordering for finance data

## Tests to run

### During development:
- `uv run pytest tests/test_module3a.py -v` - Run after implementation

### Final verification (all must pass):
1. `uv run pytest tests/test_module3a.py` - All 7 tests pass
2. `uv run tools_check.py --as E017` - Lists EXP-0033 only
3. `uv run tools_check.py --as E012` - Lists EXP-0031, EXP-0027 (E012's claims)
4. `uv run check.py` - All checks pass

## What we will NOT do

- **No changes to mcp_runtime.py:** The connection and authentication handling is already complete
- **No changes to test_module3a.py:** Tests are locked
- **No changes to handler.py or main.py:** The agent that calls this tool comes in Module 3b
- **No new CSV files or data structures:** Use existing data/expense_claims.csv as-is
- **No new dependencies:** Use only stdlib csv module and existing imports
- **No changes to existing search_handbook tool:** Only add the new tool below the marked comment
- **No database or caching:** Direct CSV read on each call is fine for this dataset size

## Work order

1. Add `GetMyExpenseClaimsInput` Pydantic model (empty class)
2. Define `get_my_expense_claims` function with `@mcp.tool()` decorator
3. Write the tool's docstring for the AI model
4. Implement the function body:
   - Get and validate asker_id
   - Read CSV with csv.DictReader
   - Filter to asker's claims
   - Sort by expense_date descending
   - Convert amounts to int
   - Log if employee not found
   - Return JSON
5. Test with pytest
6. Test with tools_check.py for E017 and E012
7. Run check.py

The implementation is straightforward: one function following an existing pattern. The critical security property (asker from _meta, not from arguments) is enforced by the FastMCP framework once we declare the empty input model.

## Security verification steps

After implementation, verify these security properties:

1. **No input parameters:** Check that the tool's JSON schema has no "properties" field
2. **Asker from metadata:** Verify `asker_id_from(ctx)` is called, never from arguments
3. **Filter enforced:** Confirm CSV filtering uses `row["employee_id"] == asker_id`
4. **Error on missing asker:** Test that calls without _meta.asker_id fail appropriately

These are tested automatically, but understanding them is key to the security model.
