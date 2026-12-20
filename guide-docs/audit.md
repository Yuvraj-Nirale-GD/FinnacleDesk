# Module 5 Audit Trail

## Start, 2026-12-20T10:38:08Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject links (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md. Read links.py, approvals.py, approval_pages.py, tests/test_module5.py and checklist.

**Decision:** Moving to Requirements stage.

## Requirements, 2026-12-20T10:39:36Z
**Student said:** "go on"

**Done:** Creating requirement verification questions.

**Decision:** Waiting for answers.

## Requirements (continued), 2026-12-20T11:07:28Z
**Student said:** "Requirements are answered you will see some contradiction just verify before executing"

**Done:** Found contradiction in Question 1 answer, clarified with student.

**Decision:** Clarifying validation order.

## Requirements (continued), 2026-12-20T11:07:28Z
**Student said:** "if token is expired return invalid and if token does not matches just reject the application"

**Done:** Further clarification requested about test expectations.

**Decision:** Confirming understanding.

## Requirements (continued), 2026-12-20T11:07:28Z
**Student said:** "if signature matches : check of expirey : return approptiate outcome, if signature does not match just reject teh application"

**Done:** Confirmed validation order: format → signature → expiry. Invalid signature rejects immediately without checking expiry.

**Decision:** Student approved answers: Q1=A, Q2=A, Q3=A, Q4=A, Q5=B&C.

## Requirements (continued), 2026-12-20T11:07:28Z
**Student said:** "yup"

**Done:** Writing requirements.md.

**Decision:** Waiting for approval.

## Requirements (approved), 2026-12-20T11:09:06Z
**Student said:** "approved"

**Done:** Requirements approved. All checklist items pass: token format, validation rules, and first-click-wins are documented with their tests.

**Decision:** Moving to Execution Plan stage.

## Execution Plan, 2026-12-20T11:09:53Z
**Student said:** "approved"

**Done:** Execution plan approved. Only links.py changes; given files unchanged; tests identified.

**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-20T11:10:55Z
**Student said:** "approved"

**Done:** Code generation plan approved. 8 steps with checkboxes; hmac.compare_digest confirmed; guarded UPDATE confirmed; no commit confirmed.

**Decision:** Starting code implementation.

## Code Implementation Complete, 2026-12-20T11:15:00Z (approximate)

**Done:** Implemented all four functions in links.py:
- `sign()`: HMAC-SHA256 signature using hmac.new()
- `make_token()`: Builds claim_id.decision.expires_at.signature format
- `check_token()`: Validates format, signature (with hmac.compare_digest), and expiry
- `record_decision()`: Guarded UPDATE with status='manager_review' in WHERE clause

**Tests:** All Module 5 tests pass. All previous module tests pass.

**Done Checks:** All success criteria met:
1. `uv run pytest tests/test_module5.py` - passed
2. `uv run pytest` - all tests passed
3. `uv run approvals.py list` - showed waiting claims with links
4. `uv run approvals.py decide "<link>"` - recorded decision correctly, second attempt showed "already recorded"
5. `uv run check.py` - all checks passed

**Decision:** Module 5 complete.

## Interview Checklist Updated, 2026-12-20

**Done:** Filled in comprehensive answers for all 8 interview questions in interview-checklist.md with:
- Specific file names and line numbers
- Actual token counts and performance metrics
- Real examples from the codebase
- Technical details about algorithms and data structures
- Git history references and module progression

**Status:** Ready for final commit.
