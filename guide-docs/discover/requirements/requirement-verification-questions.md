# Requirements Verification Questions - Module 3a

## Question 1: Empty input model structure
The tool must accept no inputs. Should the Pydantic model be:

**A.** An empty class `class GetMyExpenseClaimsInput(BaseModel): pass`  
**B.** Not use a Pydantic model at all since there are no inputs  
**C.** Use a model with `model_config = ConfigDict(extra='forbid')` to explicitly block any inputs  
**D.** Other (please describe)

**Recommended:** A - An empty class  
**Why:** Follows the pattern in search_handbook where there's a separate input model. It's explicit and clear that inputs are checked (they're just zero inputs).

[Answer]:a

---

## Question 2: Error message when asker is missing
When a call has no asker_id in _meta, what should the error message say?

**A.** "Missing asker_id in request metadata"  
**B.** "No asker identified. This tool requires authentication."  
**C.** Simply "asker_id required"  
**D.** Other (please describe)

**Recommended:** B - "No asker identified. This tool requires authentication."  
**Why:** More informative for debugging, explains why it's required (authentication/security context).

[Answer]:b

---

## Question 3: Sorting order for "newest first"
Should we sort by submitted_on date or expense_date to determine "newest first"?

**A.** Sort by submitted_on (when the claim was submitted)  
**B.** Sort by expense_date (when the expense occurred)  
**C.** Sort by claim_id (assuming higher IDs are newer)  
**D.** Other (please describe)

**Recommended:** A - Sort by submitted_on  
**Why:** "Newest" for a claim typically means most recently submitted. The test checks claim_id order (EXP-0031 before EXP-0027), and looking at the data, submitted_on determines this order.

[Answer]:b
---

## Question 4: Handling unknown employee IDs
When the asker_id doesn't exist in employees.csv, should we:

**A.** Return an empty list (no claims found)  
**B.** Raise an error "Unknown employee"  
**C.** Log a warning but return empty list  
**D.** Other (please describe)

**Recommended:** A - Return an empty list  
**Why:** The test `test_an_unknown_employee_gets_no_claims` expects `[]`. It's not an error to ask - they just have no claims.

[Answer]:d : It should return a log stating that asker id not available.

---

## Question 5: CSV reading approach
How should we read the expense_claims.csv file?

**A.** Use Python's csv.DictReader  
**B.** Use pandas.read_csv  
**C.** Read with pathlib and parse manually  
**D.** Other (please describe)

**Recommended:** A - Use csv.DictReader  
**Why:** Lightweight, no extra dependencies beyond stdlib, appropriate for the small dataset. Pandas is overkill here.

[Answer]:A

---

## Question 6: Field format validation
Should we validate/convert the data types from CSV (dates, amounts) or return them as-is?

**A.** Return strings exactly as they appear in CSV (dates as "YYYY-MM-DD", amounts as strings like "650")  
**B.** Convert amounts to float, keep dates as strings  
**C.** Convert amounts to int (they're rupees with no decimals), keep dates as strings  
**D.** Other (please describe)

**Recommended:** C - Convert amounts to int, keep dates as strings  
**Why:** Looking at the CSV, amounts are whole numbers. The description says "amounts in rupees" - returning them as integers is more useful for the AI. Dates should stay as YYYY-MM-DD strings as specified.

[Answer]:C

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **CSV location**: The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root (where server.py runs from).

2. **CSV structure**: The CSV has these columns in order: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

3. **All claims have all fields**: No missing/empty fields in the CSV that would require special handling.

4. **Tool declaration pattern**: Following search_handbook's pattern with @mcp.tool() decorator, Context parameter, and json.dumps() return.

5. **Logging approach**: Use logger.info() for normal operations (like search_handbook does), writing to stderr automatically.

6. **No authentication needed**: The asker_id in _meta is already validated by the desk - the tool just needs to check it exists.

7. **Result format**: Return JSON string (not Python dict) using json.dumps() with ensure_ascii=False, matching search_handbook pattern.

8. **Empty arguments**: The FastMCP framework allows tools with no parameters beyond ctx: Context.

Please confirm these assumptions are correct, or let me know if any need adjustment.
