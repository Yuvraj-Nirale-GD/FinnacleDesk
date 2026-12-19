# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py` - Add staff ID detection
**Current state:** Contains only a stub function that raises NotImplementedError

**Changes:**
- Import `re` for regex pattern matching
- Implement `refusal_for(text, asker_id)`:
  - Compile regex pattern for staff IDs: `\b[Ee]\d{3}\b` (word boundary, E or e, 3 digits)
  - Find all matches in the text
  - Check if any match is different from asker_id (case-insensitive comparison)
  - If found, return `{"title": "...", "reason": "..."}` with clear employee-facing message
  - Otherwise return None

**Why this approach:** Regex with word boundaries catches "E012" and "e012" but not false matches like "expense012". Case-insensitive comparison allows users to type "e012" when their ID is "E012".

### 2. `agent.py` - Add LangGraph agent
**Current state:** Contains only a stub function that raises NotImplementedError

**Changes:**
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import typing: `TypedDict` for state schema
- Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- Import types: `from google.genai import types`
- Import time: `import time` for tool timing

- Define `AgentState(TypedDict)` with fields:
  - `conversation`: list of Content objects (the growing conversation with Gemini)
  - `tools`: list of tool schemas (fetched once at start)
  - `asker_id`: str (who is asking, for tool calls)
  - `tool_calls`: list (the model's latest tool requests, for routing)
  - `reply`: str (the model's final text answer)
  - `steps`: list (execution trace)
  - `ai_calls`: int (counter for the guardrail)
  - `input_tokens`: int (summed)
  - `output_tokens`: int (summed)
  - `total_tokens`: int (summed)
  - `tool_results`: list of dicts (for handler's citation logic)

- Implement async `model_step(state: AgentState) -> AgentState`:
  - Call `call_model(state["conversation"], state["tools"])`
  - Increment ai_calls counter
  - Append result["content"] to conversation (Gemini needs its own reply back)
  - Update reply with result["text"]
  - Append ai_step() to steps list
  - Sum up tokens
  - Store result["tool_calls"] in state["tool_calls"] for routing
  - Return updated state

- Implement async `tool_step(state: AgentState) -> AgentState`:
  - For each tool call in state["tool_calls"]:
    - Start timer
    - Try to call_tool(session, call.name, call.args, state["asker_id"])
    - Record result or exception
    - Calculate seconds
    - Append tool_step() to steps list
    - If result is not an error and not None, append to tool_results as {"name": name, "data": result}
  - Build tool_reply() Content from all calls and results
  - Append tool_reply to conversation
  - Clear state["tool_calls"] (ready for next model turn)
  - Return updated state

- Implement `route_after_model(state: AgentState) -> str`:
  - If `state["tool_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`: return "tool_step"
  - Otherwise: return END

- Implement `answer(session, text, asker_id)`:
  - Fetch tools: `tools = await list_tools(session)`
  - Build initial state with the user's message: `conversation=[types.Content(role="user", parts=[types.Part(text=text)])]`
  - Create StateGraph: `graph = StateGraph(AgentState)`
  - Add nodes: `graph.add_node("model_step", model_step)`, `graph.add_node("tool_step", tool_step)`
  - Set entry point: `graph.set_entry_point("model_step")`
  - Add conditional edge from model_step: `graph.add_conditional_edges("model_step", route_after_model)`
  - Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
  - Compile: `app = graph.compile()`
  - Invoke with session in state: `final = await app.ainvoke({...initial_state, "session": session})`
  - Return dict with reply, steps, ai_calls, tokens, tool_results

**Why this approach:** LangGraph's StateGraph gives us a clean way to express the loop: model → route → tools → model. All state changes happen in nodes, the edge just decides the path. The state schema includes everything we need to return at the end.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module3b.py` already cover:
- Guard refusing other employee IDs
- Guard allowing no ID or asker's own ID
- Agent calling tool then answering
- Steps in correct order
- Token summation
- 4-call limit enforcement
- Two messages through the chat endpoint

I may add an optional test file for edge cases like:
- Multiple staff IDs in one message
- Tool errors (what the model receives)
- Zero tools requested (direct answer)

## What I Will Not Do

As specified in the requirements:
- ❌ Not adding conversation memory (each message is independent)
- ❌ Not implementing clarifying questions back to user
- ❌ Not creating YAML allow-lists for tools per employee
- ❌ Not implementing streaming responses
- ❌ Not adding user approval/confirmation for tool calls
- ❌ Not changing any given files: `mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`

## Execution Order

1. **Implement guard first** - simpler, can test it standalone
2. **Implement agent** - more complex, depends on understanding LangGraph
3. **Run all tests** - verify both pieces work together
4. **Test through ask.py** - verify the full flow with real outputs
5. **Run check.py** - verify all checks pass

## Implementation Complexity

**Guard:** Simple - one regex, one loop, one comparison. ~15 lines of code.

**Agent:** Moderate - LangGraph setup with state management. ~120 lines of code with proper structure and comments.

**Total estimated changes:** ~135 lines across 2 files.
