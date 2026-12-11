# Module 5: Requirement Verification Questions

## Question 1: Error handling for malformed tokens

When `check_token()` receives a malformed token (wrong number of parts, non-hex signature, non-digit expiry), what should it return?

**A.** Return `("invalid", "", "")` for all malformed tokens (recommended)  
**B.** Return `("invalid", claim_id, decision)` with partial data if any parts are readable  
**C.** Raise a ValueError with a descriptive message  
**D.** Return different error codes for different malformation types  
**E.** Other (please describe)

**Recommendation: A** — The docstring says "For 'invalid', return '' for claim_id and decision", which means no partial data. This keeps the interface simple and doesn't leak information about which part failed.

[Answer]:A

---

## Question 2: Validation strictness for claim ID format

Should `check_token()` validate that the claim ID matches the pattern `EXP-` followed by digits?

**A.** Yes, reject tokens where claim_id doesn't match `EXP-\d+` (recommended)  
**B.** No, accept any claim_id format as long as the signature is valid  
**C.** Accept both `EXP-NNNN` and `RC-NNNN` patterns  
**D.** Only check that claim_id is not empty  
**E.** Other (please describe)

**Recommendation: A** — The docstring says "claim IDs look like EXP-0035", and the test validates this pattern. Strict validation prevents accepting tokens for invalid claim IDs.

[Answer]:A

---

## Question 3: Handling digits in expiry field

The docstring says the expiry must be "digits". Should we accept leading zeros or very large numbers?

**A.** Accept any string of 1-12 digits, including leading zeros (recommended)  
**B.** Reject expiry values with leading zeros  
**C.** Accept unlimited-length digit strings  
**D.** Validate that the timestamp is reasonable (e.g., not in the distant past)  
**E.** Other (please describe)

**Recommendation: A** — The regex pattern in `approvals.py` shows `\d{1,12}`, which accepts 1-12 digits. Leading zeros are harmless since we convert to int. The expiry validation happens separately (checking against `now`).

[Answer]:A

---

## Question 4: Signature case sensitivity

Should `check_token()` accept uppercase hexadecimal in the signature, or only lowercase?

**A.** Accept only lowercase hex (recommended)  
**B.** Accept both upper and lowercase hex  
**C.** Accept mixed case  
**D.** Convert to lowercase before validation  
**E.** Other (please describe)

**Recommendation: A** — The docstring for `sign()` says "64 lower-case hexadecimal characters", and the test validates this. The token format is strict to prevent multiple valid representations of the same signature.

[Answer]:A

---

## Question 5: Return value when record_decision finds claim doesn't exist

What should `record_decision()` return if the claim_id doesn't exist in the database?

**A.** Return False, same as when status is not 'manager_review' (recommended)  
**B.** Return True to indicate "first" (vacuous truth)  
**C.** Raise an exception  
**D.** Return None to distinguish from False  
**E.** Other (please describe)

**Recommendation: A** — The WHERE clause checks both `claim_id = ?` AND `status = 'manager_review'`. If the claim doesn't exist, the row count is 0, so the function returns False, meaning "this was not the first click" (or more accurately, "no decision was recorded").

[Answer]:A

---

## Question 6: Whitespace in token input

Should `check_token()` strip whitespace from the token before validating?

**A.** No, the token must be exact with no surrounding whitespace (recommended)  
**B.** Yes, strip leading and trailing whitespace  
**C.** Strip all whitespace including internal spaces  
**D.** Only strip if it comes from a URL parameter  
**E.** Other (please describe)

**Recommendation: A** — The function signature accepts a `token: str` with no mention of normalization. `approvals.py` calls `.strip()` before passing the token to `links.check_token()`, so the stripping is the caller's responsibility. Our function validates the exact string it receives.

[Answer]:A
