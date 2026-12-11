# Module 5: Requirements

## Goal

Implement four functions in `links.py` that make manager approval links tamper-proof and ensure only the first decision counts.

**Three things must be true:**
1. **A changed link is refused.** Each link carries an HMAC-SHA256 signature. Changing a single character anywhere in the link breaks the signature, and `check_token()` returns "invalid".
2. **An expired link is refused.** Each link has an expiry time. If the manager opens the link at or after that time, `check_token()` returns "expired".
3. **A second click changes nothing.** If the manager clicks Approve twice, or Approve then Reject, only the first click is recorded. The second returns `False` and the database stays unchanged.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 of the payload (as UTF-8 bytes) using the given key, as 64 lowercase hexadecimal characters.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Different payloads or different keys produce different signatures. All characters in the result are `0-9` or `a-f`.

### FR2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is the output of `sign()` applied to the string made by joining the first three parts with dots.

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string starting with `"EXP-0035.approve."` and containing exactly three dots (four parts total). Passing that token to `check_token()` with the same key and a time before expiry returns `("ok", "EXP-0035", "approve")`.

### FR3: Check a token
`check_token(token, key, now)` returns a tuple `(outcome, claim_id, decision)`:
- **outcome = "ok"**: the token has the right form (claim ID like `EXP-0035`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex characters), the signature matches, and `now < expires_at`.
- **outcome = "expired"**: the token has the right form and the signature matches, but `now >= expires_at`.
- **outcome = "invalid"**: the token has the wrong form or the signature doesn't match. Return `""` for both `claim_id` and `decision`.

The signature is compared using `hmac.compare_digest()`, never `==`, so the time taken is constant and reveals nothing about which characters matched.

**Test:** A token made with `make_token()` and checked before its expiry returns `"ok"`. Changing any single character in any part (claim ID, decision, expiry, or signature) returns `"invalid"`. A token signed with a different key returns `"invalid"`. A token checked at or after its expiry time returns `"expired"` with the claim ID and decision still present.

### FR4: Record a decision, first click wins
`record_decision(conn, claim_id, new_status)` sets the claim's `status` to `new_status` and `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. It returns `True` if the update changed a row (this was the first click), or `False` if it changed nothing (someone already decided). It does not commit; the caller manages the transaction.

The function uses one UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause checks both conditions together, so if the status is anything other than `"manager_review"`, the row count is zero.

**Test:** A claim with `status = "manager_review"`: calling `record_decision(conn, claim_id, "approved")` returns `True` and the database row changes to `status = "approved"`, `decided_by = "manager"`. Calling it again (even with `"rejected"`) returns `False` and nothing changes. A claim whose status is not `"manager_review"`: calling `record_decision()` returns `False` and nothing changes.

## Guardrails

**G1: Links cannot be forged**  
The signature is HMAC-SHA256 over `claim_id.decision.expires_at` as a single string. Changing any character in the token breaks the signature. `check_token()` recomputes the HMAC from the first three parts and compares it with the signature using `hmac.compare_digest()`, which takes constant time regardless of how many characters match, so an attacker cannot learn anything from the time taken.

**G2: Only the first decision is recorded**  
`record_decision()` uses one guarded UPDATE whose WHERE clause is `claim_id = ? AND status = 'manager_review'`. If two clicks happen at the same instant, the database serializes them: the first finds the status is `"manager_review"` and changes it, the second finds the status has changed and updates zero rows. There is no separate read-then-write, so there is no race.

**G3: The secret key never leaves its file**  
The key is stored in `data/approval.key`, which is in `.gitignore`. `approvals.py` reads it and passes it to the functions in `links.py` as a parameter. The functions in `links.py` never print, log, or store the key.

## How Each Requirement Will Be Tested

1. **Unit tests:** `tests/test_module5.py` (locked) contains tests for all four functions: valid signatures, changed characters, forged signatures, expired tokens, first-click and second-click behavior, and claims not waiting.

2. **Integration test:** `uv run approvals.py list` shows a waiting claim with Approve and Reject links. `uv run approvals.py decide "<approve link>"` prints `"Decision recorded: approved"`. Running the same command again prints `"Decision already recorded"`.

3. **Code quality:** `uv run check.py` passes every line.

4. **Regression:** `uv run pytest` passes all tests, including those from earlier modules.
