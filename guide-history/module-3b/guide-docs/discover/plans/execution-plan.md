# Execution Plan: Module 4 - decide_claim()

## Files to Change

### 1. `claim_rules.py` (modify)
Replace the `NotImplementedError` stub with the complete implementation of `decide_claim()`. This is the only file that changes.

**What it will contain:**
- Helper function to normalize vendor names (strip, collapse spaces, uppercase)
- Helper function to build the duplicate detection set from earlier_claims
- Main logic: check FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
- Decision logic: approve if all pass, refuse if FIN-008 or FIN-003 fail, manager_review otherwise
- Return structure with decision, decided_by, and checks list

**Estimated size:** Add approximately 60-70 lines of code.

## Tests to Run

### Module 4 tests (new)
Run `uv run pytest tests/test_module4.py` to verify the three rules work correctly:
- Approval when all rules pass
- Refusal for duplicates (FIN-008)
- Refusal for late claims (FIN-003)
- Manager review for over-limit or unknown grade
- Edge cases: exactly at limit, 30 vs 31 days, vendor normalization

**Expected result:** All 11 tests pass.

### Regression tests (existing)
Run `uv run pytest` to confirm earlier modules (1, 2, 3a, 3b) still work.

**Expected result:** All tests pass, no failures introduced.

### Integration test
Run `uv run ask.py --receipt receipts/RC-14.png --as E012` (reads the receipt) then `uv run ask.py "Yes, file it" --as E012` (confirms and files it).

**Expected result:** Terminal output shows "Approved automatically (AUTO-001)". RC-14 is a valid meal receipt dated 2026-12-08, amount ₹1,800, for employee E012 grade 3, within all limits.

### Code quality check
Run `uv run check.py` to verify imports, formatting, and type hints.

**Expected result:** All lines PASS.

## What We Will Not Do

- **No changes to the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other existing application code.

- **No changes to the locked test file:** `tests/test_module4.py` remains exactly as given.

- **No new features beyond the three rules:** No logging, no audit trail entries from within decide_claim, no additional validation. Those belong in claim_decision.py, which is already complete.

- **No optimization beyond the duplicate set:** The function is called once per claim, so simple, clear code is better than premature optimization.

- **No user stories stage:** This module has one deliverable (a pure function), so user stories aren't needed.

## Implementation Order

1. Write vendor normalization helper function
2. Write duplicate set builder helper function  
3. Implement FIN-001 meal limit check
4. Implement FIN-003 deadline check
5. Implement FIN-008 duplicate check
6. Implement decision logic (approve/refuse/manager_review)
7. Build and return the result structure
8. Run all tests and verify

This is one unit of work: a single function in one file, delivered together with its tests passing.
