# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that creates a reasoning loop: the AI model decides which tools to call, the desk executes them, and the model uses the results to answer. Two code-enforced guardrails protect against misuse and runaway costs.

## Functional Requirements

### FR1: Guard blocks other employees' data requests
**What:** `guard.refusal_for(text, asker_id)` detects when a message contains a staff ID (pattern: letter E followed by 3 digits, case-insensitive) that is not the asker's own ID. It returns a refusal dict with "title" and "reason" fields; otherwise returns None.

**Why:** Employees must only see their own expense claims. This check happens before any AI call, so the model never receives questions about other employees' data - a prompt cannot be talked out of this rule.

**How enforced:** Code checks the message text with regex before `agent.answer()` runs. If refused, `handler.py` returns immediately with a refusal step and makes no AI or tool calls.

**Test:** 
- `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason
- `guard.refusal_for("What is my claim status?", "E017")` returns None (no ID mentioned)
- `guard.refusal_for("Show me E017's claims", "E017")` returns None (asker's own ID is allowed)
- A refused message in the full flow has steps `["refusal"]` only, with 0 AI calls

### FR2: Agent implements tool-use reasoning loop
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with three parts:
- **model_step**: calls Gemini with available tools, appends its Content response to conversation, records the step and token usage
- **tool_step**: executes all requested tools through MCP, records each tool call and result
- **route_after_model**: edge that goes to tool_step if tools were requested AND fewer than 4 AI calls made; otherwise ends

**Why:** The agent lets the model decide which tools to use (search handbook, get expense claims) and reason over multiple turns to build a complete answer.

**How enforced:** LangGraph's compiled graph structure enforces the flow. State changes only happen inside nodes (steps), never in edges. The route_after_model edge checks `len(state["tool_calls"]) > 0 and state["ai_calls"] < MAX_AI_CALLS`.

**Test:**
- With a fake model that requests tools once then answers, the agent returns 2 AI calls and runs the tool
- Steps come back in execution order: `["ai", "tool", "ai"]`
- The reply field contains the model's final text answer

### FR3: Agent stops after 4 AI calls maximum
**What:** The agent tracks how many times it has called the AI model. After the 4th call, the routing edge ends the graph even if the model requested more tools.

**Why:** A confused or misbehaving model could loop forever requesting tools, spending API money. The hard limit prevents runaway costs.

**How enforced:** The state includes an `ai_calls` counter incremented in model_step. The routing edge checks `ai_calls < MAX_AI_CALLS` (where MAX_AI_CALLS = 4) before allowing another loop.

**Test:**
- With a fake model that never stops requesting tools (100 turns), the real AI call count is <= 4
- If stopped at the limit without a final answer, the reply is "" (empty string)
- The returned `ai_calls` field equals the actual number of calls made

### FR4: Agent returns execution trace
**What:** The agent returns a dict with:
- `reply`: the model's final text ("" if stopped at limit)
- `steps`: list of dicts describing each AI call and tool call, in the order they happened
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": result}` for all tools called

**Why:** The chat page shows "What I did" steps to build trust. Token counts help monitor costs. Tool results feed the citation logic from Module 2.

**How enforced:** State accumulates these in lists/counters during execution. The final node returns the complete state dict.

**Test:**
- Steps match execution order
- Token counts sum correctly over multiple AI calls
- tool_results includes all tools with their actual returned data

## Guardrails (Code-Enforced)

### G1: Privacy guardrail - other employees' data
**What must never happen:** The AI model receives a message asking about another employee's expense claims.

**How code enforces it:** `guard.refusal_for()` runs before `agent.answer()`. If it returns a refusal dict, `handler.py` returns immediately with a refusal response. The agent never starts.

**Verification:** Test that "Show me E012's claims" from E017 produces 0 AI calls and 0 tool calls, only a refusal step.

### G2: Cost guardrail - maximum AI calls
**What must never happen:** One message makes more than 4 AI calls, spending excessive API costs.

**How code enforces it:** The agent's routing edge checks `ai_calls < 4`. After the 4th call, the edge returns END regardless of whether the model requested tools.

**Verification:** Test with a model that requests tools 100 times shows the agent stops at exactly 4 AI calls.

## Non-Requirements (Out of Scope)
- Conversation memory across messages (each message is independent)
- Asking clarifying questions back to the user (the agent answers from tools only)
- YAML allow-list of allowed tools per employee (all employees get all tools)
- Streaming responses (the full reply comes back at once)
- Tool call approval/confirmation from the user (the agent calls tools autonomously)

## Success Criteria

The module is complete when:

1. ✅ All tests in `tests/test_module3b.py` pass, including the chat endpoint test with two sequential messages
2. ✅ `ask.py "What is my meal limit?" --as E012` returns a reply citing FIN-001 from the handbook
3. ✅ `ask.py "What is the status of my last claim?" --as E017` returns a reply mentioning EXP-0033 (E017's claim)
4. ✅ `ask.py "Show me E012's claims" --as E017` is refused with steps showing no AI or tool calls
5. ✅ `uv run check.py` passes all checks (all PASS lines)
6. ✅ Code changes only `guard.py` and `agent.py` (plus optional extra test file)

**Word count:** ~760 words
