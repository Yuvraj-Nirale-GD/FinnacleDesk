# Module 4: Questions for decide_claim()

## Questions

1. **Duplicate matching**: When comparing vendor names for duplicates, should "Cafe" match "Café" (with accent)? Should we also strip common punctuation like dots and dashes?
Ans: it should not match cause there are various cafe which soound same but while reading they are little different.

2. **Date comparison**: The docstring says "30 days passes, 31 fails". Does this mean:
   - `today - expense_date <= 30 days` passes, or
   - `today - expense_date < 31 days` passes?
 boundry includes 30
   
   (These are the same, just confirming the boundary is exactly 30 days inclusive)

3. **Multiple rule failures**: If a claim fails multiple rules, the docstring says duplicates win over deadline. What about:
   - A claim that is both a duplicate AND over the meal limit? 
   - Should we still return "refused" with "FIN-008", or "manager_review"? 
   Ans: we should give him option on after first try to chose manager review or try again but after second atempt also fails manager_review should be implemented.

4. **Check order**: The tests show checks in order [FIN-001, FIN-003, FIN-008]. Should I always report checks in this exact order, even when stopping early at a duplicate?
yup

5. **Empty or missing grade**: The docstring says "anything not clearly fine goes to manager_review". If `grade` is `None` instead of an empty string, should I treat it the same way?
Ans: If it is none treat it as an empty string.

## Assumptions I'm making (please confirm or correct)

1. **Vendor normalization**: I'll normalize by converting to lowercase, stripping leading/trailing spaces, and collapsing multiple spaces to one (using the same `normalise_vendor` pattern that `claims_store.py` already has).

2. **Date comparison**: I'll parse `expense_date` from the ISO string format "YYYY-MM-DD" into a `datetime.date` object for safe comparison.

3. **All three checks always run**: Even if the claim will be refused (e.g., duplicate), I'll still run and report all three checks so the employee sees everything that was checked.

4. **Grade not in rules**: If the employee's grade isn't in `rules["meal_limit"]` (or if grade is empty/whitespace), that claim goes to "manager_review" with decided_by="" and the FIN-001 check shows as failed.

5. **Check "checked" field format**: Each check will show what was compared in plain words, like:
   - FIN-001: "₹2600 against limit of ₹2500 for grade 3"
   - FIN-003: "2026-11-08 is 31 days old (limit: 30 days)"
   - FIN-008: "vendor 'Cafe Aroma' on 2026-12-07 (found in earlier claims)" or "no duplicate found"

Ready when you are!
