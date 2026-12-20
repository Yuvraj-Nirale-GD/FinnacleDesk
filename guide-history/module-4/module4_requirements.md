# Module 4: decide_claim() Requirements

## Goal
Implement the three business rules (FIN-001, FIN-003, FIN-008) in pure Python code that cannot be manipulated by prompt injection or AI confusion.

## Deliverable
Fill in `decide_claim()` in `claim_rules.py` to decide whether a claim should be approved, refused, or sent for manager review.

## Rules (in order of precedence)

### FIN-001: Meal Limit
- Each grade has a maximum meal amount (grade "1": ₹1500, "2": ₹2000, "3": ₹2500)
- Amount at or under the limit passes
- Amount over the limit fails → manager_review
- Grade not in the rules or empty/None → manager_review (we don't know the limit)

### FIN-003: Deadline (30 days)
- Expense date must be at most 30 days old (30 days passes, 31 fails)
- Compare as `datetime.date` objects: `(today - expense_date).days <= 30`
- Past deadline → refused with FIN-003

### FIN-008: Duplicate Detection
- Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` once
- Normalize vendors: lowercase, strip spaces, collapse multiple spaces to one (same as `claims_store.normalise_vendor`)
- Each duplicate check is a single O(1) lookup in the set
- If found → refused with FIN-008

## Decision Logic

**Always run all three checks** and include them in the result, even if we know the outcome early.

**Precedence** (what gets returned when multiple rules fail):
1. If FIN-008 fails (duplicate) → `{"decision": "refused", "decided_by": "FIN-008"}`
2. Else if FIN-003 fails (deadline) → `{"decision": "refused", "decided_by": "FIN-003"}`
3. Else if all three pass → `{"decision": "approved", "decided_by": "AUTO-001"}`
4. Otherwise (e.g., FIN-001 fails, or unknown grade) → `{"decision": "manager_review", "decided_by": ""}`

## Check Format

Each check is a dict:
```python
{
    "rule_id": "FIN-001",
    "name": "Meal limit for grade",
    "checked": "₹2600 against limit of ₹2500 for grade 3",
    "passed": False
}
```

**Checked field format**:
- FIN-001: "₹{amount} against limit of ₹{limit} for grade {grade}" (or "no limit known for grade {grade}" if missing)
- FIN-003: "{expense_date} is {days} days old (limit: 30 days)"
- FIN-008: "vendor '{vendor}' on {expense_date}" with result "not found in earlier claims" or "found in earlier claims"

## Constraints

- Pure function: no AI calls, no file I/O, no database, no system clock
- All inputs arrive as function arguments
- No external dependencies beyond `datetime.date`
- Must pass all locked tests in `tests/test_module4.py`

## Edge Cases

- Grade is `None` → treat as empty string → manager_review
- Grade not in rules → manager_review
- Empty vendor name → still check for duplicates (normalize to empty string)
- Zero or negative amount → FIN-001 check still runs (will likely fail or go to manager_review depending on limit)
- Multiple rule failures → precedence order above determines the result

## Success Criteria

1. All tests in `tests/test_module4.py` pass
2. All existing tests still pass
3. Manual test with RC-14 results in "Approved automatically (AUTO-001)"
4. `uv run check.py` passes
