# Module 5: Execution Plan

## Files to Change

**Only one file changes:**

1. **links.py** — Fill in the four empty functions:
   - `sign(payload, key)` — Use `hmac.new()` with SHA256 to hash the payload, return the hex digest
   - `make_token(claim_id, decision, expires_at, key)` — Join the three parts with dots, call `sign()`, append the signature
   - `check_token(token, key, now)` — Parse the four parts, validate each part's format, recompute the signature, compare with `hmac.compare_digest()`, check expiry
   - `record_decision(conn, claim_id, new_status)` — Execute one UPDATE with WHERE checking `claim_id = ?` AND `status = 'manager_review'`, return whether rowcount is 1

## Tests to Run

1. **Module 5 unit tests:** `uv run pytest tests/test_module5.py` — Tests all four functions with valid inputs, changed characters, wrong keys, expired tokens, first-click and second-click behavior

2. **Full test suite:** `uv run pytest` — Ensures earlier modules still pass

3. **Integration test via terminal:** 
   - `uv run approvals.py list` — Shows a waiting claim with Approve and Reject links
   - `uv run approvals.py decide "<approve link>"` — Records the decision, prints "Decision recorded: approved"
   - Run the same command again — Prints "Decision already recorded"

4. **Code quality:** `uv run check.py` — Validates style and correctness

## What Will Not Be Done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` — these are given and locked
- No web page testing — the terminal commands test the full flow
- No new test files — the locked tests are complete
- No changes to the database schema — the claims table already has the columns we need
- No changes to `.gitignore` — `data/approval.key` is already listed

## Order of Work

1. Implement `sign()` — The foundation for the other functions
2. Implement `make_token()` — Uses `sign()` to create tokens
3. Implement `check_token()` — Validates tokens by calling `sign()` again and comparing
4. Implement `record_decision()` — The database update with "first click wins" logic
5. Run all tests and verify success criteria
