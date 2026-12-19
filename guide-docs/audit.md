# Audit Trail - Module 3a: The claims tool

## Start, 2026-12-19T11:02:12Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing MCP server pattern, test file, claims data structure, and tools_check.py. Created `guide-state.md` and `audit.md`.

**Decision:** Moving to Requirements stage - will create questions file for clarification before writing requirements.

## Requirements (Discover), 2026-12-19T11:08:45Z
**Student said:** "go on, I have answered the questions now you can proceed"

**Done:** Received answers to all 6 requirement verification questions. Clarified sorting (expense_date descending) and unknown employee handling (return [] with log message).

**Decision:** Writing requirements.md based on confirmed answers.

## Requirements approval, 2026-12-19T11:11:23Z
**Student said:** "approved"

**Done:** Requirements approved.

**Decision:** Moving to Execution Plan stage.

## Execution Plan approval, 2026-12-19T11:14:08Z
**Student said:** "approved"

**Done:** Execution plan approved.

**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan approval, 2026-12-19T11:17:34Z
**Student said:** "go on"

**Done:** Code generation plan approved.

**Decision:** Starting code implementation.

## Code and test run complete, 2026-12-19T11:21:47Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3a: the claims tool\"."

**Done:** Tool implemented and tested. All success criteria pass: pytest (7 passed), tools_check.py for E017 (only EXP-0033), tools_check.py for E012 (EXP-0031, EXP-0027), check.py (8/8 passed).

**Decision:** Updating guide-state.md and audit.md, then staging files and checking for keys before commit.

## Finish, 2026-12-19T11:58:44Z
**Done:** Key check passed (no keys in staged files). Committed 8 files with message "Module 3a: the claims tool". Commit hash: 78b753c

**Module 3a complete:**
- One MCP tool implemented: get_my_expense_claims
- Security enforced: employees see only their own claims via _meta authentication
- All tests pass (7 passed)
- Tools_check.py verified for E017 (EXP-0033 only) and E012 (EXP-0031, EXP-0027)
- Code quality checks pass (8/8)
- Working directory clean
