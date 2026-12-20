# Requirement Verification Questions - Module 5

## Question 1: Token validation order
When `check_token()` finds multiple problems with a token (wrong format AND expired, or forged signature AND expired), which outcome should it return?

A. Return "invalid" for any format or signature problem, even if also expired (recommended)
B. Return "expired" if the expiry check fails, regardless of other problems
C. Check expiry first, then format and signature
D. Other (please describe)

**Recommendation:** A - Return "invalid" for format/signature problems first. This prevents an attacker from learning whether a forged token would have been valid if not expired. The test `test_an_expired_link_is_refused()` expects "expired" only when the token is otherwise well-formed.

[Answer]: C : if it is expired it should return invalid, but if it is tampered it should reject the claim directly.

## Question 2: Empty or whitespace-only tokens
How should `check_token()` handle empty strings, whitespace, or None values?

A. Return ("invalid", "", "") immediately (recommended)
B. Let the parsing fail naturally and catch exceptions
C. Strip whitespace first, then validate
D. Other (please describe)

**Recommendation:** A - Return invalid immediately. The docstring says "wrong form" is invalid, and an empty string has the wrong form. The test `test_a_badly_formed_token_is_refused()` includes an empty string.

[Answer]:A

## Question 3: Claim ID and decision validation
What format rules should `check_token()` enforce on claim_id and decision before checking the signature?

A. Claim ID matches pattern "EXP-\d+" and decision is exactly "approve" or "reject" (recommended)
B. Any non-empty strings are accepted; signature verification is enough
C. Check only that they don't contain dots (since dots separate token parts)
D. Other (please describe)

**Recommendation:** A - The docstring explicitly says "claim IDs look like EXP-0035, the decision is approve or reject" as part of "wrong form" validation. This prevents the signature check from running on clearly invalid inputs.

[Answer]:A

## Question 4: Transaction isolation in record_decision()
Since `record_decision()` doesn't commit and `approvals.py` manages the transaction, should the function verify it's running inside a transaction?

A. No, trust the caller to manage transactions correctly (recommended)
B. Yes, check `conn.in_transaction` and raise an error if not
C. Yes, but only log a warning rather than raising an error
D. Other (please describe)

**Recommendation:** A - The docstring clearly states "approvals.py runs this inside its own transaction" as a contract. The function should trust its caller. Adding checks would complicate the code without preventing mistakes, since the caller controls when commit happens anyway.

[Answer]:A

## Question 5: Expiry timestamp validation
Should `check_token()` validate that the expiry timestamp is a reasonable value (not negative, not absurdly far in the future)?

A. No, only check that it's digits and can be parsed as an integer (recommended)
B. Yes, reject timestamps before Unix epoch (< 0)
C. Yes, reject timestamps more than 10 years in the future
D. Other (please describe)

**Recommendation:** A - The docstring says "the expiry is digits" for format validation, and expired means "now is at or after the expiry". A timestamp far in the future is valid but won't be expired. The signature already proves the desk created this expiry value, so additional range checks aren't needed for security.

[Answer]:b&c

## Assumptions

1. **Signature encoding:** The signature is lowercase hexadecimal (64 characters for 32 bytes of SHA-256), as shown in the test `test_the_signature_is_hmac_sha256_in_hex()`.

2. **Token parsing:** A valid token has exactly 3 dots, creating 4 parts: claim_id, decision, expiry, signature.

3. **Database consistency:** The `record_decision()` function assumes the claims table has the columns it needs (claim_id, status, decided_by) and that foreign key constraints are already enforced at the database level.

4. **No special characters in claim IDs:** Claim IDs follow the pattern EXP-\d+ (EXP- followed by digits), so they won't contain dots or other characters that could break token parsing.

5. **UTF-8 encoding:** When signing a payload string, we encode it as UTF-8 bytes before passing it to HMAC, as specified in the `sign()` docstring.

6. **Race condition handling:** Two simultaneous clicks on different decisions (approve and reject) for the same claim are safe because the UPDATE's WHERE clause includes `status = 'manager_review'`, so only the first UPDATE that runs will find a matching row.
