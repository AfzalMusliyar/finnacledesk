# Code Generation Plan: Module 4 - decide_claim()

This plan lists every step to implement `decide_claim()` in `claim_rules.py`. Each checkbox is ticked when that step is complete.

---

## Step 1: Write helper function to normalize vendor names
- [x] Add `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Strip leading and trailing whitespace
- [x] Collapse multiple consecutive spaces to single space
- [x] Convert to uppercase
- [x] Return normalized string
- [x] Add docstring explaining normalization for duplicate detection

**Why:** Vendor matching must ignore "Cafe  Aroma " vs "CAFE AROMA". This function centralizes the normalization logic, making it testable and consistent.

---

## Step 2: Write helper function to build duplicate detection set
- [x] Add `_build_duplicate_set(earlier_claims: list[dict]) -> set[tuple[str, str]]` function
- [x] Iterate through earlier_claims once
- [x] For each claim, extract vendor and expense_date
- [x] Normalize the vendor using `_normalize_vendor()`
- [x] Add tuple `(normalized_vendor, expense_date)` to the set
- [x] Return the completed set
- [x] Add docstring explaining the set structure

**Why:** Building the set once gives O(1) lookup for duplicates. With 1,000 earlier claims, we do 1,000 operations once, not 1,000 comparisons per new claim.

---

## Step 3: Parse and validate inputs in decide_claim()
- [x] Parse `expense_date` string to `datetime.date` object using `date.fromisoformat()`
- [x] Extract `amount`, `grade`, `vendor` from the claim dict
- [x] Get `meal_limit` dict and `max_age_days` from rules dict
- [x] Build the duplicate set by calling `_build_duplicate_set(earlier_claims)`

**Why:** Parsing the date immediately ensures we're comparing dates, not strings. Extracting values early makes the rest of the code clearer.

---

## Step 4: Implement FIN-001 meal limit check
- [x] Look up the grade in `rules["meal_limit"]` dict
- [x] If grade not found, set `limit = None` (triggers manager_review)
- [x] If grade found, get the limit value
- [x] Check if `amount <= limit`
- [x] Build check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<amount> against the grade <grade> limit of <limit>", "passed": bool}`
- [x] Store result for later decision logic

**Why:** The meal limit depends on the employee's grade. No limit found means we can't approve automatically, so it goes to manager_review.

---

## Step 5: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check if `age <= rules["max_age_days"]`
- [x] Build check dict: `{"rule_id": "FIN-003", "name": "Submission deadline", "checked": "<age> days old, against the <max_age_days>-day deadline", "passed": bool}`
- [x] Store result for later decision logic

**Why:** 30 days passes, 31 fails. The `.days` attribute of a timedelta gives us the exact day count.

---

## Step 6: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor using `_normalize_vendor(claim["vendor"])`
- [x] Create lookup tuple: `(normalized_vendor, expense_date)` (use the parsed date as a string in YYYY-MM-DD format)
- [x] Check if the tuple exists in the duplicate set: `is_duplicate = lookup_tuple in duplicate_set`
- [x] Build check dict: `{"rule_id": "FIN-008", "name": "Duplicate claim", "checked": "vendor '<vendor>' on <date> against <n> earlier claims", "passed": not is_duplicate}`
- [x] Store result for later decision logic

**Why:** Set lookup is O(1). We check the normalized vendor and exact date, so "Cafe Aroma" on Dec 7 doesn't match "Cafe Aroma" on Dec 2.

---

## Step 7: Determine decision and decided_by
- [x] Create checks list with the three check dicts in order: FIN-001, FIN-003, FIN-008
- [x] If FIN-008 failed (duplicate), set `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 failed (deadline), set `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if FIN-001 failed (over limit or no limit), set `decision = "manager_review"`, `decided_by = ""`
- [x] Else all three passed, set `decision = "approved"`, `decided_by = "AUTO-001"`

**Why:** This order implements the precedence: duplicate wins over deadline, refusals are explicit, anything unclear goes to manager_review.

---

## Step 8: Build and return the result structure
- [x] Return dict: `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Verify the return matches the docstring contract

**Why:** The return structure is defined by the docstring and expected by claim_decision.py and the tests.

---

## Step 9: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all tests (including earlier modules) pass
- [x] Run the integration test with RC-14 and confirm AUTO-001 approval
- [x] Run `uv run check.py` and confirm all lines PASS

**Why:** Tests prove the implementation is correct. The integration test proves it works end-to-end with real data.

---

**Total steps:** 9 (each with sub-tasks)
**Estimated implementation time:** One pass through all steps, then test and fix any issues.
