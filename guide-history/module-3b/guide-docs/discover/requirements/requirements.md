# Requirements: Module 4 - decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review. The decision applies three finance rules in pure Python code, with no AI involved, so the logic cannot be manipulated by text on receipts.

## Functional Requirements

### FR-1: Apply three rules in order
The function must check three rules in this sequence:
1. **FIN-001 Meal Limit:** The claim amount must be at or under the meal limit for the employee's grade
2. **FIN-003 Deadline:** The expense must be at most 30 days old (30 days passes, 31 fails)
3. **FIN-008 Duplicate:** The claim must not duplicate an earlier claim (same vendor and date)

**Test:** All three rules appear in the returned checks list, in order FIN-001, FIN-003, FIN-008.

### FR-2: Approve only when all rules pass
When all three rules pass, return `decision: "approved"` with `decided_by: "AUTO-001"`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` - a valid claim returns approved/AUTO-001.

### FR-3: Refuse duplicates
A claim with the same vendor and expense date as an earlier claim is refused with `decided_by: "FIN-008"`. Vendor matching ignores capitals and extra spaces: "Cafe  Aroma " matches "CAFE AROMA".

**Test:** `test_a_duplicate_is_refused_by_fin_008` - same vendor (normalized) and date returns refused/FIN-008.

### FR-4: Refuse claims past the deadline
A claim more than 30 days old is refused with `decided_by: "FIN-003"`. Dates are compared using `datetime.date` objects: `(today - expense_date).days <= 30` passes.

**Test:** `test_thirty_one_days_old_is_refused_by_fin_003` - 31 days old returns refused/FIN-003.

### FR-5: Duplicate refusal takes precedence
When a claim is both a duplicate and past the deadline, refuse it with `decided_by: "FIN-008"` (not FIN-003). Duplicates are a more serious issue (potential fraud).

**Test:** `test_a_duplicate_wins_over_the_deadline` - a duplicate that's also late returns FIN-008, not FIN-003.

### FR-6: Send unclear cases to manager review
Any claim that isn't clearly fine goes to `decision: "manager_review"` with `decided_by: ""` (empty), never to approval. Examples:
- Amount over the grade's meal limit
- Employee's grade not found in the meal limits
- Empty or unknown grade

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` and `test_no_known_limit_for_the_grade_goes_to_the_manager` both return manager_review.

### FR-7: Exact limit passes
A claim for exactly the meal limit amount passes FIN-001. "At or under the limit" includes the limit itself.

**Test:** `test_exactly_at_the_meal_limit_passes` - ₹2,500 against a ₹2,500 limit is approved.

### FR-8: Return detailed checks
Every decision returns a checks list with three items (one per rule), each containing:
- `rule_id`: "FIN-001", "FIN-003", or "FIN-008"
- `name`: Human-readable rule name
- `checked`: Plain English description of what was compared (e.g., "₹2,600 against the grade 3 limit of ₹2,500")
- `passed`: Boolean result

**Test:** `test_each_check_says_what_was_compared` - every check has a checked field and a boolean passed field.

## Guardrails

### GR-1: Pure function - no external dependencies
`decide_claim()` must not call:
- AI models or APIs
- File system operations
- Database queries
- System clock (`datetime.now()`)

Everything needed arrives as function arguments. This makes the function easy to test and impossible to manipulate with external data.

**How enforced:** The function signature requires all inputs as parameters. Tests pass fixed values (TODAY as a constant, rules as a dict) so any external call would break the tests.

### GR-2: Efficient duplicate detection
Duplicates are detected using a set (or dict) of `(normalized_vendor, date)` pairs, built once from `earlier_claims` before checking. Each duplicate check is then O(1) lookup, not O(n) iteration.

Vendor normalization: strip leading/trailing whitespace, collapse multiple spaces to one, convert to uppercase.

**How enforced:** Code review and understanding that this pattern scales: with 1,000 earlier claims, we do 1,000 operations once to build the set, then one lookup per claim, not 1,000 comparisons per claim.

### GR-3: Type-safe date comparison
Dates are compared as `datetime.date` objects, never as strings. The expense_date string "YYYY-MM-DD" is parsed to a date object immediately.

**How enforced:** Use `datetime.date.fromisoformat(expense_date)` to parse. Any format error raises an exception, failing fast rather than silently comparing strings incorrectly.

### GR-4: Fail safe to manager review
When the decision logic encounters any unexpected situation (grade not in limits, invalid data), it defaults to `manager_review`, never to `approved`. Approval requires explicit confirmation that all rules pass.

**How enforced:** The decision is explicitly set to "approved" only in the one code path where all three rule checks pass. All other paths set "manager_review" or "refused".

## Summary

This module implements the three core finance rules (meal limit, deadline, duplicate) in 50-70 lines of pure Python. The function takes all inputs as arguments, making it testable with no external dependencies. Duplicates are found efficiently with a pre-built set. Any ambiguous case goes to a person, never to automatic approval. The result is a decision system that cannot be fooled by manipulated receipt text, because it only looks at structured facts: numbers, dates, and normalized vendor names.
