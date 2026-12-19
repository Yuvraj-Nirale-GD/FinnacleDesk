"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph. All fields updated in nodes, never in edges."""
    conversation: list[types.Content]  # Growing conversation with Gemini
    tools: list[dict]  # MCP tool schemas
    asker_id: str  # Who is asking (for tool calls)
    session: ClientSession  # MCP session for calling tools
    tool_calls: list  # Latest model's tool requests (for routing)
    reply: str  # Model's final text answer
    steps: list[dict]  # Execution trace for "What I did"
    ai_calls: int  # Counter for cost guardrail
    input_tokens: int  # Summed across all AI calls
    output_tokens: int  # Summed across all AI calls
    total_tokens: int  # Summed across all AI calls
    tool_results: list[dict]  # For handler's citation logic


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model. It decides to answer or request tools."""
    # Call Gemini with the current conversation and available tools
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call counter
    ai_calls = state["ai_calls"] + 1
    
    # Append Gemini's response to conversation (it needs its own Content back)
    conversation = state["conversation"].copy()
    conversation.append(result["content"])
    
    # Update reply with the model's text (may be empty if it only requested tools)
    reply = result["text"]
    
    # Record this AI call in the execution trace
    steps = state["steps"].copy()
    steps.append(ai_step(ai_calls, result))
    
    # Sum up token usage
    usage = result["usage_metadata"]
    input_tokens = state["input_tokens"] + usage["input_tokens"]
    output_tokens = state["output_tokens"] + usage["output_tokens"]
    total_tokens = state["total_tokens"] + usage["total_tokens"]
    
    # Store tool calls for routing decision
    tool_calls = result["tool_calls"]
    
    return {
        **state,
        "conversation": conversation,
        "ai_calls": ai_calls,
        "reply": reply,
        "steps": steps,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "tool_calls": tool_calls,
    }


async def tool_step(state: AgentState) -> AgentState:
    """Execute all requested tools and give results back to the model."""
    calls_and_results = []
    steps = state["steps"].copy()
    tool_results = state["tool_results"].copy()
    
    # Call each tool the model requested
    for call in state["tool_calls"]:
        start = time.time()
        
        try:
            # Call the MCP tool with the asker's ID in metadata
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            # If the tool fails, pass the error to the model
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Record this tool call in the execution trace
        steps.append(make_tool_step(call.name, result, seconds))
        
        # Save successful tool results for citation logic (Module 2)
        if not isinstance(result, Exception) and result is not None:
            tool_results.append({"name": call.name, "data": result})
        
        # Collect for the tool reply message
        calls_and_results.append((call, result))
    
    # Build the tool reply message for Gemini
    conversation = state["conversation"].copy()
    conversation.append(tool_reply(calls_and_results))
    
    return {
        **state,
        "conversation": conversation,
        "tool_calls": [],  # Clear for next round
        "steps": steps,
        "tool_results": tool_results,
    }


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step. Routes to tools or ends."""
    # Go to tools if the model requested them AND we haven't hit the limit
    if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    
    # Otherwise end (model gave final answer, or hit the 4-call limit)
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Fetch available tools from MCP server
    tools = await list_tools(session)
    
    # Build initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
        "tool_calls": [],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the LangGraph StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes (steps where state changes happen)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add edges (routing logic, no state changes)
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the shape handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
