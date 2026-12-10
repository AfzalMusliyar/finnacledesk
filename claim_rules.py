"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name for duplicate detection.
    
    Strips leading/trailing whitespace, collapses multiple spaces to one, converts to uppercase.
    Example: "Cafe  Aroma " becomes "CAFE AROMA".
    """
    return " ".join(vendor.split()).upper()


def _build_duplicate_set(earlier_claims: list[dict]) -> set[tuple[str, str]]:
    """Build a set of (normalized_vendor, date) tuples from earlier claims for O(1) duplicate lookup.
    
    Each earlier claim must have 'vendor' and 'expense_date' keys.
    Returns a set where each element is (normalized_vendor, expense_date).
    """
    duplicates = set()
    for earlier in earlier_claims:
        normalized = _normalize_vendor(earlier["vendor"])
        duplicates.add((normalized, earlier["expense_date"]))
    return duplicates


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
    # Parse inputs
    expense_date = date.fromisoformat(claim["expense_date"])
    amount = float(claim["amount"])
    grade = claim["grade"]
    vendor = claim["vendor"]
    
    meal_limits = rules["meal_limit"]
    max_age_days = rules["max_age_days"]
    duplicate_set = _build_duplicate_set(earlier_claims)
    
    # FIN-001: Meal limit check
    limit = meal_limits.get(grade)
    if limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no meal limit in the rules"
    else:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against the grade {grade} limit of ₹{limit:,.2f}"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Deadline check
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    fin003_checked = f"{age_days} days old, against the {max_age_days}-day deadline"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(vendor)
    lookup_key = (normalized_vendor, claim["expense_date"])
    is_duplicate = lookup_key in duplicate_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{vendor}' on {claim['expense_date']} against {len(earlier_claims)} earlier claims"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Build checks list in order
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Determine decision and decided_by
    if not fin008_passed:
        # Duplicate takes precedence
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        # Over limit or no limit known - goes to manager
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
