# Execution Plan - Module 5: Signed Approval Links

## Files to Change

### 1. links.py (modify)
Implement the four empty functions:
- `sign()` - HMAC-SHA256 signature generation
- `make_token()` - Token assembly with signature
- `check_token()` - Token validation (format, signature, expiry)
- `record_decision()` - Atomic decision recording with SQL UPDATE

**Why this order:** These functions have dependencies. `sign()` is used by `make_token()` and `check_token()`. Each function can be implemented and unit-tested independently.

## Tests to Run

### Module 5 tests
Run `uv run pytest tests/test_module5.py` to verify:
- Signature generation produces correct HMAC-SHA256
- Tokens are correctly formatted and validated
- Tampered, expired, and malformed tokens are rejected
- First click records decision; second click returns False

### All project tests
Run `uv run pytest` to ensure no regression in earlier modules.

### Integration tests (success criteria)
1. `uv run approvals.py list` - Shows waiting claims with Approve/Reject links
2. `uv run approvals.py decide "<approve link>"` - Records decision once
3. `uv run check.py` - Code quality checks pass

## What We Will Not Do

- **Not changing given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged
- **Not adding web endpoints:** The `/manager` and `/approve` routes already exist in `approval_pages.py`
- **Not managing the secret key:** `approvals.py` already handles key creation and loading from `data/approval.key`
- **Not creating database tables:** `approvals.py` already has the schema and table creation
- **Not implementing transaction management:** `approvals.py` already wraps `record_decision()` in BEGIN/COMMIT
- **Not adding logging:** The existing logging in `approvals.py` is sufficient

## Implementation Approach

**Single unit of work:** Implement all four functions in `links.py` together, since they form one cohesive security mechanism. The functions are small (each under 20 lines) and their contracts are precisely defined by the docstrings and tests.

**Verification strategy:** Run the module tests after each function is complete, then run all tests and integration commands at the end.
