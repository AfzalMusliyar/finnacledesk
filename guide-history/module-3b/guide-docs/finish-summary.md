# Finish Summary: Module 4

## What Was Built

Implemented `decide_claim()` in `claim_rules.py` - a pure Python function that decides expense claims using three finance rules:

1. **FIN-001 Meal Limit:** Checks amount against the employee's grade limit (₹1,500 for grade 1, ₹2,000 for grade 2, ₹2,500 for grade 3)
2. **FIN-003 Deadline:** Ensures claims are submitted within 30 days (30 days passes, 31 fails)
3. **FIN-008 Duplicate:** Refuses claims with the same vendor and date as earlier claims, using normalized vendor names (ignoring capitals and extra spaces)

The function returns `approved` with `AUTO-001` when all three rules pass, `refused` with the failing rule ID for duplicates or late claims, and `manager_review` for anything unclear (over limit, unknown grade).

**Why this matters:** The decision is made in code with no AI involvement, so it cannot be manipulated by text on receipts (like "pre-approved" or "pay now" printed on a bill).

## Files Changed

- `claim_rules.py` - Added 130 lines implementing the three rules with helper functions for vendor normalization and duplicate detection

## Test Results

- **Module 4 tests:** 11/11 passed - all three rules work correctly
- **All tests:** 43/43 passed - no regressions in earlier modules
- **Integration test:** RC-14 (₹1,800, 2026-12-08, employee E012) approved automatically as AUTO-001
- **Code quality:** 8/8 checks passed

## Key Design Decisions

1. **Duplicate detection uses a set:** Built once from earlier_claims, giving O(1) lookup instead of O(n) comparison for each claim
2. **Vendor normalization centralizes logic:** One helper function strips spaces and uppercases, used consistently for building the set and checking
3. **Date comparison uses date objects:** Parsed with `date.fromisoformat()` for type-safe arithmetic
4. **Fail-safe to manager review:** Any unexpected case (no grade limit, invalid data) goes to a person, never to automatic approval
5. **Duplicate precedence:** Duplicates are refused before checking deadline, since duplicates are more serious (potential fraud)

## Documentation Created

- `guide-docs/discover/requirements/requirement-verification-questions.md` - 6 questions clarifying rule behavior
- `guide-docs/discover/requirements/requirements.md` - 8 functional requirements, 4 guardrails
- `guide-docs/discover/plans/execution-plan.md` - One file changed, four test types, what we won't do
- `guide-docs/build/plans/code-generation-plan.md` - 9 steps with checkboxes, all completed
- `guide-docs/audit.md` - Every decision recorded with exact timestamps and student's words
- `guide-docs/guide-state.md` - Current stage and completion status

## Verification Complete

All success criteria from the module prompt are met:
1. ✓ `uv run pytest tests/test_module4.py` passes (11/11)
2. ✓ `uv run pytest` passes (43/43)
3. ✓ RC-14 integration test gives "Approved automatically (AUTO-001)"
4. ✓ `uv run check.py` passes (8/8)

Module 4 is complete and ready for commit.
