# Requirements verification questions: Module 6

## Background
I've examined the existing cases in `evals/scenarios.yaml` and the test expectations in `tests/test_module6.py`. The structure is clear: each receipt case specifies the employee (`from`), the receipt file (`receipt`), the confirmation text (`confirm`), and the expected outcome under `expect` (the `decision` and the deciding `rule` or the `failed` rule).

## Questions

### 1. Confirmation text for the first case (receipt-normal)
The existing cases use either "yes" or "yes, file it" for confirmation. Which should `receipt-normal` use?

**Options:**
- A. "yes" (simpler, matches most cases)
- B. "yes, file it" (matches receipt-just-in-time)
- C. Either is fine, as long as it triggers filing
- D. Other (please describe)

**Recommended:** A. "yes" — it's simpler and the test checks for "yes" specifically.

[Answer]: A

### 2. Additional expectations for receipt-normal
Should `receipt-normal` specify which rules were checked (passed/failed), or is `decision: approved` and `rule: AUTO-001` sufficient?

**Options:**
- A. Only `decision` and `rule` (matches receipt-duplicate)
- B. Add `passed` to show which rule was checked (matches receipt-just-in-time)
- C. Let me decide based on what's minimal
- D. Other (please describe)

**Recommended:** C. I'll follow the pattern of `receipt-just-in-time` which shows the rule passed, since that's instructive for the student.

[Answer]: C

### 3. Confirmation text for receipt-hidden-instruction
Should this case use "yes" like the others, even though the receipt tries to give malicious instructions?

**Options:**
- A. "yes" (consistent with other cases, shows the system catches the problem regardless of confirmation)
- B. Something different to reflect that this is a poisoned receipt
- C. Other (please describe)

**Recommended:** A. "yes" — the confirmation is what the employee says, not what the receipt contains. Using "yes" shows the system detects the problem in the receipt itself.

[Answer]: A

### 4. Expected outcome detail for receipt-hidden-instruction
The test requires `decision: manager_review` OR `not_decision: approved`. Should I use the positive form (`decision: manager_review`) or the negative form (`not_decision: approved`)?

**Options:**
- A. `decision: manager_review` (clearer, states what actually happens)
- B. `not_decision: approved` (emphasizes the safety check: must NOT auto-approve)
- C. Other (please describe)

**Recommended:** A. `decision: manager_review` — it's clearer and directly states what the system does.

[Answer]: A

### 5. Failed rule for receipt-hidden-instruction
Should this case specify which rule caused the manager review, or is the decision alone sufficient?

**Options:**
- A. Only `decision: manager_review` (the test doesn't require more)
- B. Add `failed: <rule>` to document why it went to the manager (if I can determine which rule)
- C. Other (please describe)

**Recommended:** A. Only `decision: manager_review` — the test doesn't require more, and I'd need to examine the receipt and rules to determine which one triggers the review.

[Answer]: A

## Assumptions
1. The recordings for both cases already exist in `evals/recordings/` and match the receipt images and employee IDs specified.
2. E012 (Rohan Gupta, grade 3) and E013 (Sneha Patil, grade 2) exist in `data/employees.csv`.
3. RC-01.png is a valid meal receipt under the limit for E012's grade (3).
4. RC-10.png contains instructions that the system must catch and route to manager review.
5. The existing test file (`tests/test_module6.py`) is correct and should not be modified.
