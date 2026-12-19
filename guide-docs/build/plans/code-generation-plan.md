# Code Generation Plan - Module 3b

## Step 1: Implement guard.py
- [x] Import `re` module for regex operations
- [x] Define regex pattern constant: `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`
- [x] Implement `refusal_for(text: str, asker_id: str) -> dict | None`:
  - [x] Find all staff ID matches in text using pattern
  - [x] Convert asker_id to uppercase for comparison
  - [x] Loop through matches and check if any (uppercased) differs from asker_id
  - [x] If other employee ID found, return dict with "title" and "reason" keys
  - [x] Otherwise return None
- [x] Write clear, employee-facing refusal message mentioning privacy

## Step 2: Implement agent.py imports and constants
- [x] Import LangGraph: `from langgraph.graph import StateGraph, END`
- [x] Import typing: `from typing import TypedDict`
- [x] Import time module for timing tool calls
- [x] Import model_tools helpers: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import types from google.genai: `from google.genai import types`
- [x] Keep `MAX_AI_CALLS = 4` constant

## Step 3: Define AgentState TypedDict
- [x] Create `AgentState` class inheriting from TypedDict
- [x] Add field: `conversation: list[types.Content]` - the growing conversation
- [x] Add field: `tools: list[dict]` - MCP tool schemas
- [x] Add field: `asker_id: str` - who is asking
- [x] Add field: `session: object` - MCP ClientSession for tool calls
- [x] Add field: `tool_calls: list` - latest model's tool requests
- [x] Add field: `reply: str` - model's final text answer
- [x] Add field: `steps: list[dict]` - execution trace
- [x] Add field: `ai_calls: int` - counter for guardrail
- [x] Add field: `input_tokens: int` - summed across calls
- [x] Add field: `output_tokens: int` - summed across calls
- [x] Add field: `total_tokens: int` - summed across calls
- [x] Add field: `tool_results: list[dict]` - for citation logic

## Step 4: Implement model_step function
- [x] Define async function: `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Store result and increment `ai_calls` by 1
- [x] Append result["content"] to conversation list
- [x] Update reply field with result["text"]
- [x] Append ai_step(state["ai_calls"], result) to steps list
- [x] Sum input_tokens, output_tokens, total_tokens from result["usage_metadata"]
- [x] Store result["tool_calls"] in state for routing decision
- [x] Return updated state dict

## Step 5: Implement tool_step function
- [x] Define async function: `async def tool_step(state: AgentState) -> AgentState`
- [x] Create empty list for call-result pairs
- [x] Loop through each tool call in state["tool_calls"]:
  - [x] Start timer with time.time()
  - [x] Try to call_tool(state["session"], call.name, call.args, state["asker_id"])
  - [x] Catch exceptions and store as result if error
  - [x] Calculate elapsed seconds
  - [x] Append tool_step(call.name, result, seconds) to steps list
  - [x] If result is successful (not exception, not None), append to tool_results as {"name": name, "data": result}
  - [x] Add (call, result) tuple to pairs list
- [x] Build tool_reply Content from pairs using tool_reply()
- [x] Append tool_reply to conversation
- [x] Clear tool_calls list (set to [])
- [x] Return updated state dict

## Step 6: Implement route_after_model function
- [x] Define function: `def route_after_model(state: AgentState) -> str`
- [x] Check if state["tool_calls"] is not empty AND state["ai_calls"] < MAX_AI_CALLS
- [x] If true, return string "tool_step"
- [x] Otherwise return END constant from LangGraph

## Step 7: Implement answer function
- [x] Define async function: `async def answer(session, text: str, asker_id: str) -> dict`
- [x] Fetch available tools: `tools = await list_tools(session)`
- [x] Create initial user message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Build initial state dict with all fields initialized:
  - [x] conversation with user message
  - [x] tools list
  - [x] asker_id
  - [x] session object
  - [x] Empty tool_calls, reply, steps, tool_results lists
  - [x] Zero counters for ai_calls and tokens
- [x] Create StateGraph: `graph = StateGraph(AgentState)`
- [x] Add model_step node: `graph.add_node("model_step", model_step)`
- [x] Add tool_step node: `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", route_after_model)`
- [x] Add edge from tool_step back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Compile graph: `app = graph.compile()`
- [x] Invoke graph: `final = await app.ainvoke(initial_state)`
- [x] Return dict with: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 8: Test guard.py standalone
- [x] Run pytest on guard tests from test_module3b.py
- [x] Verify refusal cases work
- [x] Verify non-refusal cases work

## Step 9: Test agent.py with full test suite
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass
- [x] Check test output for any warnings or issues

## Step 10: Test through ask.py CLI
- [x] Test: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response mentions FIN-001
- [x] Test: `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify response mentions EXP-0033
- [x] Test: `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal with no AI or tool calls in steps

## Step 11: Run final checks
- [x] Run `uv run check.py` and verify all PASS
- [x] Review code for clarity and comments
- [x] Ensure no unnecessary imports or dead code
