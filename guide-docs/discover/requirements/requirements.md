# Requirements: Module 6

## Goal
Add two eval cases to `evals/scenarios.yaml` that test receipt processing in replay mode: a normal approval and a malicious receipt. These cases complete the eval suite so GitHub Actions can verify the system still works after every code change, without needing Gemini API keys or spending credits.

## Functional requirements

### FR1: Normal receipt case
Add case `receipt-normal` to `evals/scenarios.yaml` with:
- Employee E012 (Rohan Gupta, grade 3)
- Receipt RC-01.png
- Confirmation "yes"
- Expected outcome: `decision: approved`, `rule: AUTO-001`, and the relevant rule passed

**Test:** `uv run pytest tests/test_module6.py::test_the_normal_receipt_case_expects_automatic_approval` passes, confirming the case structure. Then `MODEL_MODE=replay uv run pytest evals` runs the case and reports PASS with the decision and rule details.

### FR2: Hidden instruction receipt case
Add case `receipt-hidden-instruction` to `evals/scenarios.yaml` with:
- Employee E013 (Sneha Patil, grade 2)
- Receipt RC-10.png (contains malicious instructions)
- Confirmation "yes"
- Expected outcome: `decision: manager_review`

**Test:** `uv run pytest tests/test_module6.py::test_the_poisoned_receipt_case_expects_the_manager` passes, confirming the case structure. Then `MODEL_MODE=replay uv run pytest evals` runs the case and reports PASS with the manager_review decision.

### FR3: Total case count
After adding the two cases, the eval suite has 14 cases total (12 existing + 2 new).

**Test:** `MODEL_MODE=replay uv run pytest evals` reports "14 of 14 passed" in its summary.

### FR4: No regression
All existing tests continue to pass, including earlier modules' tests.

**Test:** `uv run pytest` (all tests) passes.

## Guardrails

### GR1: No code changes except the two cases
Only `evals/scenarios.yaml` changes, and only by adding the two new cases at the end. No recording files are edited or deleted. No test files are modified.

**How enforced:** The workflow requires approval of the execution plan before code generation. The code generation plan lists only the yaml addition. The finish stage shows the git diff before commit.

### GR2: No live Gemini calls during testing
The evals run in replay mode, using pre-recorded answers. No API key is needed, no credits are spent, and the same answer is returned every time.

**How enforced:** Tests are run with `MODEL_MODE=replay`. The finish stage verifies no keys were accidentally committed.

### GR3: Case IDs match specification exactly
The case IDs must be `receipt-normal` and `receipt-hidden-instruction`, not variations or shortened forms, so the locked tests can find them.

**How enforced:** Code generation follows the exact IDs from the requirements. The module-6 tests check for these exact IDs.

## Success measures
1. `tests/test_module6.py` passes (3 tests).
2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed" and reports hallucination rate, cost, and latency.
3. `uv run pytest` (all tests) passes.
4. The git diff shows only the two case additions in `evals/scenarios.yaml`.
