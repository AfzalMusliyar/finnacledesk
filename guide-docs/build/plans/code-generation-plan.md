# Module 5: Code Generation Plan

## Step 1: Import the required modules
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` at the top of links.py

## Step 2: Implement sign()
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest using `.hexdigest()`

## Step 3: Implement make_token()
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with the joined string and key
- [x] Return the payload with the signature appended: `f"{payload}.{signature}"`

## Step 4: Implement check_token() - parse and validate format
- [x] Split the token by dots into parts
- [x] Check that there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expires_at_str, and signature from parts
- [x] Validate claim_id matches pattern `EXP-` followed by digits using regex
- [x] Validate decision is either "approve" or "reject"
- [x] Validate expires_at_str is 1-12 digits using regex
- [x] Validate signature is exactly 64 lowercase hex characters using regex
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement check_token() - verify signature
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Call `sign()` with the reconstructed payload and key to get expected_signature
- [x] Compare signature with expected_signature using `hmac.compare_digest(signature, expected_signature)`
- [x] If they don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() - check expiry
- [x] Convert expires_at_str to integer: `expires_at = int(expires_at_str)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`

## Step 7: Implement record_decision()
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, "manager", claim_id)`
- [x] Get the cursor from execute: `cursor = conn.execute(...)`
- [x] Check if rowcount is 1: `return cursor.rowcount == 1`

## Step 8: Run the tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run check.py` and verify all checks pass

## Step 9: Run integration tests
- [x] Run `uv run approvals.py list` and verify a waiting claim appears with links (file RC-10 as E013 if none exists)
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"
