# Requirements Verification Questions: Module 4

Please answer each question below. Mark your chosen option (A, B, C, D, or Other) in the `[Answer]:` line.

---

## Question 1: Order of rule evaluation

When multiple rules fail (for example, a claim is both a duplicate AND past the deadline), which rule's refusal takes precedence in the `decided_by` field?

**Options:**
- A. FIN-008 (duplicate) always wins, regardless of other failures
- B. FIN-003 (deadline) takes precedence over FIN-008
- C. The first rule that fails in the order FIN-001, FIN-003, FIN-008
- D. All failures are reported; `decided_by` holds all failing rule IDs

**Recommended:** A — The test `test_a_duplicate_wins_over_the_deadline` shows FIN-008 takes precedence. This makes sense because a duplicate is a more serious issue (potential fraud) than a late submission.

[Answer]:A

---

## Question 2: What happens when a claim exactly meets the meal limit?

An employee with grade 3 (limit ₹2,500) submits a claim for exactly ₹2,500. Should this:

**Options:**
- A. Pass FIN-001 (at or under the limit passes, per the docstring)
- B. Go to manager_review (only amounts strictly under the limit pass)
- C. Pass, but flag for review as "borderline"
- D. Other (please describe)

**Recommended:** A — The docstring says "at or under the limit" and test `test_exactly_at_the_meal_limit_passes` confirms this.

[Answer]:A

---

## Question 3: Vendor normalization for duplicate detection

The rule requires matching vendors "ignoring capitals and extra spaces". Should we also:

**Options:**
- A. Only normalize capitals and collapse multiple spaces, nothing else
- B. Also strip leading/trailing whitespace
- C. Also handle punctuation differences (e.g., "Cafe-Aroma" vs "Cafe Aroma")
- D. Other (please describe)

**Recommended:** B — Strip leading/trailing spaces and collapse internal spaces, convert to uppercase for comparison. The test shows "Cafe  Aroma " (with trailing space and double internal space) must match "CAFE AROMA". Punctuation handling isn't tested, so we won't add it.

[Answer]:B

---

## Question 4: Date comparison for the 30-day deadline

The docstring says "30 days passes, 31 fails". If today is 2026-12-09 and the expense is 2026-11-09:

**Options:**
- A. This is exactly 30 days ago and passes
- B. This is 31 days ago and fails (count the starting day)
- C. Use `(today - expense_date).days <= 30` to compare
- D. Other (please describe)

**Recommended:** C — Use `(today - expense_date).days <= 30`. The test shows expense 2026-11-09 with today 2026-12-09 passes (that's 30 days), but 2026-11-08 fails (31 days).

[Answer]:C

---

## Question 5: Return structure when all rules pass

When all three rules pass, should the function return:

**Options:**
- A. `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
- B. `{"decision": "approved", "decided_by": "", "checks": [...]}` (let claim_decision.py set AUTO-001)
- C. `{"decision": "approved", "decided_by": "FIN-001", "checks": [...]}` (the last passing rule)
- D. Other (please describe)

**Recommended:** A — The docstring and test both say `decided_by` should be "AUTO-001" when approved. This tells anyone reading the logs that the automatic approval rules applied.

[Answer]:A

---

## Question 6: Grade not found in the meal limits

If the employee's grade is "4" or "" (empty string), and there's no meal limit for it in the rules, should we:

**Options:**
- A. Send to manager_review with no specific decided_by
- B. Refuse the claim with decided_by "FIN-001"
- C. Assume the highest limit (grade 3, ₹2,500)
- D. Other (please describe)

**Recommended:** A — The docstring says "anything not clearly fine goes to manager_review" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this. A missing grade isn't a refusal; it's something a person needs to look at.

[Answer]:A

---

## Assumptions

Based on the tests and docstring, I'm assuming:

1. **The expense_date in the claim is a string** in "YYYY-MM-DD" format and needs to be parsed to a `date` object for comparison.

2. **The checks list must contain exactly three items** in the order FIN-001, FIN-003, FIN-008, one for each rule, regardless of whether they pass or fail.

3. **Each check's "checked" field** should describe what was compared in plain language (e.g., "₹2,600 against the grade 3 limit of ₹2,500").

4. **The function stops checking after a refusal** in the sense that `decided_by` only names one rule, but all three checks are still performed and reported.

5. **Earlier claims format:** Each item in `earlier_claims` is a dict with at least `{"vendor": "...", "expense_date": "YYYY-MM-DD"}`.

If any of these assumptions are incorrect, please let me know in your answers.

---

**Please fill in your answers above and return this file, or simply approve if the recommended options are correct.**
