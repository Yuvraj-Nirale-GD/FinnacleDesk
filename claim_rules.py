"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    import re
    
    def normalise_vendor(vendor: str) -> str:
        """Lower case, spaces trimmed, runs of spaces inside reduced to one."""
        return re.sub(r"\s+", " ", (vendor or "").strip()).lower()
    
    def rupees(amount: float) -> str:
        """Format amount as rupees."""
        return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"
    
    # Extract claim fields
    grade = str(claim.get("grade") or "").strip()
    vendor = claim.get("vendor", "")
    expense_date_str = claim.get("expense_date", "")
    amount = float(claim.get("amount", 0))
    
    # Parse expense_date as a date object
    expense_date = date.fromisoformat(expense_date_str)
    
    # Build the duplicate detection set once: (normalized_vendor, date) pairs
    earlier_set = {
        (normalise_vendor(c.get("vendor", "")), c.get("expense_date", ""))
        for c in earlier_claims
    }
    
    checks = []
    
    # FIN-001: Meal limit
    meal_limits = rules.get("meal_limit", {})
    if grade and grade in meal_limits:
        limit = meal_limits[grade]
        passed_001 = amount <= limit
        checked_001 = f"{rupees(amount)} against limit of {rupees(limit)} for grade {grade}"
    else:
        passed_001 = False
        checked_001 = f"no limit known for grade {grade if grade else '(empty)'}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": passed_001
    })
    
    # FIN-003: Deadline (30 days)
    max_age_days = rules.get("max_age_days", 30)
    days_old = (today - expense_date).days
    passed_003 = days_old <= max_age_days
    checked_003 = f"{expense_date_str} is {days_old} days old (limit: {max_age_days} days)"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense date within deadline",
        "checked": checked_003,
        "passed": passed_003
    })
    
    # FIN-008: Duplicate
    normalized_vendor = normalise_vendor(vendor)
    is_duplicate = (normalized_vendor, expense_date_str) in earlier_set
    passed_008 = not is_duplicate
    
    if is_duplicate:
        checked_008 = f"vendor '{vendor}' on {expense_date_str}: found in earlier claims"
    else:
        checked_008 = f"vendor '{vendor}' on {expense_date_str}: not found in earlier claims"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_008,
        "passed": passed_008
    })
    
    # Decision logic with precedence
    if not passed_008:
        # Duplicate always wins
        decision = "refused"
        decided_by = "FIN-008"
    elif not passed_003:
        # Deadline failure (and not a duplicate)
        decision = "refused"
        decided_by = "FIN-003"
    elif passed_001 and passed_003 and passed_008:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed (or unknown grade), but not refused
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
