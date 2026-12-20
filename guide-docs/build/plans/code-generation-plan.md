# Code Generation Plan - Module 5: Signed Approval Links

## File: links.py

### Step 1: Import required modules
- [x] Add `import hmac` and `import hashlib` at the top of links.py
- [x] Add `import re` for pattern matching claim IDs and validating token format

**Why:** We need `hmac` and `hashlib` for HMAC-SHA256 signature generation and verification. We need `re` for validating claim ID format (EXP-\d+) and checking signature hex characters.

### Step 2: Implement sign()
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as 64 lowercase hexadecimal characters using `.hexdigest()`

**Why:** This is the foundation for all token security. The signature proves a token was created by us and hasn't been tampered with.

### Step 3: Implement make_token()
- [x] Join claim_id, decision, and expires_at with dots to form the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload + "." + signature

**Why:** The token format must match exactly: claim_id.decision.expires_at.signature. The signature covers only the first three parts.

### Step 4: Implement check_token() - Format validation
- [x] Handle empty/None tokens: return ("invalid", "", "")
- [x] Split token by dots; check exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature
- [x] Validate claim_id matches pattern `^EXP-\d+$`
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits
- [x] Validate signature is exactly 64 hexadecimal characters
- [x] Parse expiry_str to integer
- [x] If any validation fails: return ("invalid", "", "")

**Why:** We validate format before checking the signature to fail fast on obviously broken tokens. This prevents wasting CPU on cryptographic operations for junk input.

### Step 5: Implement check_token() - Expiry range validation
- [x] Check expiry is not negative (< 0)
- [x] Check expiry is not more than 10 years in the future (now + 315360000 seconds)
- [x] If out of range: return ("invalid", "", "")

**Why:** Extreme timestamp values could indicate corrupted data or attacks. 10 years is far beyond the 48-hour link lifetime.

### Step 6: Implement check_token() - Signature validation
- [x] Reconstruct payload: f"{claim_id}.{decision}.{expiry_str}"
- [x] Compute expected signature: `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected, signature)`
- [x] If mismatch: return ("invalid", "", "")

**Why:** We use `hmac.compare_digest()` instead of `==` to prevent timing attacks. If the signature doesn't match, we reject immediately without checking expiry (don't leak whether a forged token would have been expired).

### Step 7: Implement check_token() - Expiry check
- [x] If `now >= expires_at`: return ("expired", claim_id, decision)
- [x] Otherwise: return ("ok", claim_id, decision)

**Why:** Only tokens with valid signatures reach this point. For properly-signed but expired tokens, we return "expired" with the claim_id and decision so the system can show a helpful message.

### Step 8: Implement record_decision()
- [x] Execute SQL: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters (new_status, claim_id)
- [x] Get the row count from the cursor
- [x] Return `True` if row count is 1, `False` otherwise
- [x] Do not call `commit()` - the caller manages the transaction

**Why:** The WHERE clause ensures only claims still in "manager_review" status can be updated. Only one concurrent UPDATE will find a matching row, ensuring "first click wins" even under simultaneous access. The row count tells us whether this click was first.

## Verification After Each Step

- After Step 2-3: Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` and `test_a_good_link_works`
- After Step 4-7: Run `uv run pytest tests/test_module5.py` (all check_token tests)
- After Step 8: Run `uv run pytest tests/test_module5.py` (all tests including record_decision)
- Final: Run `uv run pytest` for full regression test
