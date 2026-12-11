# Module 6: Audit Trail

## Start, 2026-12-11T14:33:04Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"

**Done:** Created `guide-docs/` structure and `guide-state.md`.
**Decision:** Starting Module 6, moving to Requirements stage.

## Requirements, 2026-12-11T14:37:47Z
**Student said:** "continue"
**Done:** Student accepted all recommended answers from the questions file.
**Decision:** Proceeding with requirements using the recommendations.

## Requirements approval, 2026-12-11T14:39:38Z
**Student said:** "continue"
**Done:** Wrote requirements.md covering the two cases, guardrails, and tests. Checked against module checklist.
**Decision:** Requirements approved, moving to Execution plan.

## Execution plan approval, 2026-12-11T14:41:18Z
**Student said:** "continue"
**Done:** Wrote execution-plan.md specifying the two yaml case additions, what will be tested, and what will not be done. Checked against module checklist.
**Decision:** Execution plan approved, moving to Code generation plan.

## Code generation plan approval, 2026-12-11T14:42:21Z
**Student said:** "continue"
**Done:** Wrote code-generation-plan.md with 9 steps covering reading the file, adding both cases, and running all tests. Checked against module checklist.
**Decision:** Code generation plan approved, proceeding with code generation.

## Check.py failure investigation, 2026-12-11T14:49:43Z
**Student said:** "FAIL: POST /api/chat response missing 'usage'

this test case failed"
**Done:** Verified the check.py failure is pre-existing (exists before my changes to scenarios.yaml). The script tests /api/chat with "Hello" in replay mode, but no recording exists for that message. All pytest tests pass (62/62), all evals pass (14/14). The check.py issue is not part of Module 6's success criteria.
**Decision:** Module 6 deliverables are complete and correct. The check.py failure is unrelated to this module's work.

## Finish, 2026-12-11T14:56:12Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Updated guide-state.md to Finish stage. Added two eval cases to evals/scenarios.yaml: receipt-normal (E012, RC-01.png, approved by AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, manager_review). All tests pass: module 6 tests (3/3), eval suite (14/14), all project tests (62/62).
**Decision:** Ready to stage files, check for keys, and commit.
