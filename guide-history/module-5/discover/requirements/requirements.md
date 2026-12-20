# Requirements - Module 5: Signed Approval Links

## Goal
Implement four functions in `links.py` that create and validate cryptographically signed approval links, ensuring that links cannot be forged and that manager decisions are recorded exactly once even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign(payload, key)` function creates an HMAC-SHA256 signature of the payload string using the secret key.

**What it does:** Encodes the payload as UTF-8, computes HMAC-SHA256 with the key, and returns 64 lowercase hexadecimal characters.

**How it's tested:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the exact signature for a known input, checks that different payloads and keys produce different signatures, and confirms all characters are lowercase hex.

### FR2: Token Creation
The `make_token(claim_id, decision, expires_at, key)` function builds a signed token in the format `claim_id.decision.expires_at.signature`.

**What it does:** Joins the first three parts with dots, signs that string, and appends the signature as the fourth part.

**How it's tested:** `test_a_good_link_works()` verifies the token has exactly 3 dots and starts with the correct claim_id and decision. All validation tests depend on tokens created by this function.

### FR3: Token Validation
The `check_token(token, key, now)` function validates a token and returns `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Validation steps (in order):**
1. **Format check** - Token has exactly 3 dots; claim_id matches "EXP-\d+"; decision is "approve" or "reject"; expiry is 1-12 digits; signature is exactly 64 hex characters. If any fail: return `("invalid", "", "")`.

2. **Expiry range check** - Expiry timestamp is not negative and not more than 10 years (315,360,000 seconds) from now. If out of range: return `("invalid", "", "")`.

3. **Signature check** - Reconstruct the payload (first three parts joined by dots), sign it, and compare using `hmac.compare_digest()`. If mismatch: return `("invalid", "", "")`. Never use `==` for signature comparison to prevent timing attacks.

4. **Expiry check** - If `now >= expires_at`: return `("expired", claim_id, decision)`.

5. **Success** - Return `("ok", claim_id, decision)`.

**Security reasoning:** We check the signature before expiry. If a token is forged, we reject it immediately without revealing whether it would have been expired. We only check expiry for tokens with valid signatures (meaning we created them).

**How it's tested:**
- `test_a_good_link_works()` - Valid token returns "ok"
- `test_a_changed_letter_is_refused()` - Any character change returns "invalid"
- `test_a_link_signed_with_another_key_is_refused()` - Wrong key returns "invalid"
- `test_a_badly_formed_token_is_refused()` - Malformed tokens return "invalid"
- `test_an_expired_link_is_refused()` - Expired but valid tokens return "expired" with claim_id and decision included

### FR4: First-Click-Wins Decision Recording
The `record_decision(conn, claim_id, new_status)` function records the manager's decision only if the claim is still waiting, using one atomic database operation.

**What it does:** Executes `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. Returns `True` if the row count is 1 (this click was first), `False` if 0 (someone already decided).

**Why one guarded UPDATE:** Two clicks at the same moment could both pass a separate "read status first" check. The WHERE clause `status = 'manager_review'` ensures only one UPDATE finds a matching row. The database handles the race condition.

**How it's tested:**
- `test_the_first_click_records_the_decision()` - First click returns True and records the decision
- `test_a_second_click_changes_nothing()` - Second click returns False, status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` - Claims not in "manager_review" status return False, unchanged

## Guardrails

### G1: Timing Attack Prevention
Signature comparison uses `hmac.compare_digest()`, never `==`. This ensures comparison takes constant time regardless of how many characters match, preventing attackers from learning the signature byte-by-byte through timing measurements.

**Enforced in:** `check_token()` when comparing the reconstructed signature against the token's signature.

**Verified by:** Code review in checklist; test `test_a_link_signed_with_another_key_is_refused()` requires this to pass, though timing attacks aren't directly tested.

### G2: Race Condition Protection
`record_decision()` uses one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. No separate read-then-write. The row count determines whether this click was first.

**Enforced in:** `record_decision()` with `UPDATE ... WHERE claim_id = ? AND status = 'manager_review'`. SQLite's default isolation level ensures only one concurrent UPDATE finds a matching row.

**Verified by:** `test_a_second_click_changes_nothing()` demonstrates the second click returns False.

### G3: Transaction Boundary Respect
`record_decision()` does not commit. It trusts `approvals.py` to manage the transaction (BEGIN IMMEDIATE, COMMIT/ROLLBACK).

**Enforced in:** `record_decision()` performs only the UPDATE, no commit.

**Verified by:** Integration test in success criteria #4 shows the full transaction completes correctly.

### G4: Key Confidentiality
The secret key in `data/approval.key` is never printed, logged, or committed to version control.

**Enforced in:** Functions receive the key as a parameter but never print it. `.gitignore` already excludes `data/approval.key`.

**Verified by:** Finish checklist confirms key check on staged files finds nothing, and `git check-ignore data/approval.key` prints the file name.

## Summary
Four functions implement cryptographic link signing (HMAC-SHA256) and atomic decision recording (guarded SQL UPDATE). Signatures prevent forgery. Constant-time comparison prevents timing attacks. The guarded UPDATE ensures "first click wins" under concurrent access. The key never leaves the system.
