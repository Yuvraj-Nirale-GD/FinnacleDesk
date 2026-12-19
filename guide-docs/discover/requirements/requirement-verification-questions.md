# Requirement Verification Questions - Module 3b

## Question 1: Staff ID matching behavior
When checking if a message contains another employee's ID, should the guard match:
- A) Only exact formats like "E012" or "e012" (letter E followed by 3 digits)?
- B) Any staff ID pattern anywhere in the text, including within words (e.g., "expense012")?
- C) Only staff IDs that appear as separate words or tokens?
- D) Other (please describe)

**Recommended:** A - Only exact formats like "E012" or "e012"
**Reason:** The test cases show "E012's", "e012's", and "E013" as patterns to detect, suggesting word-boundary matching is sufficient.

[Answer]: C

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's and E015's claims"), should the guard:
- A) Refuse if ANY of them is not the asker's ID
- B) Refuse only if ALL of them are not the asker's ID
- C) Refuse only if the asker's ID is not mentioned at all
- D) Other (please describe)

**Recommended:** A - Refuse if ANY of them is not the asker's ID
**Reason:** The security guardrail should be strict - any attempt to access another employee's data should be blocked.

[Answer]:a

## Question 3: LangGraph state structure
For the agent's state graph, what fields should the state TypedDict include?
- A) Only: conversation (list of Contents), ai_calls (int), reply (str)
- B) Add: steps (list), input_tokens (int), output_tokens (int), total_tokens (int), tool_results (list)
- C) Add only what's needed for routing decisions; compute everything else at the end
- D) Other (please describe)

**Recommended:** B - Include all fields needed for the return value
**Reason:** The state needs to accumulate steps, tokens, and tool results as the graph executes, since we return them all at the end.

[Answer]:b

## Question 4: When to stop the agent loop
The agent should stop after 4 AI calls. Should it stop:
- A) Immediately when the 4th call completes, even if that call requested tools
- B) After tools are called if the 4th AI call requested them, then one more AI call to answer
- C) Before making the 4th call if 3 calls have been made
- D) Other (please describe)

**Recommended:** A - Stop immediately after the 4th AI call
**Reason:** The requirement is "stops after 4 AI calls", and the test checks `model.calls <= 4`. The model gets 4 chances to decide.

[Answer]:A but it should notify that the process is terminated beacuse of exhaustion of call limit

## Question 5: Routing edge logic
When should the routing edge send work back to the model vs ending?
- A) Back to model: tool_calls exist AND ai_calls < MAX; End otherwise
- B) Back to model: tool_calls exist; End when no tool_calls or ai_calls >= MAX
- C) Back to model: always after tools; End only after model step with no tool_calls
- D) Other (please describe)

**Recommended:** A - Check both conditions: tools requested AND under the limit
**Reason:** Need to enforce the 4-call limit while also checking if the model requested tools.

[Answer]:a

## Question 6: Empty reply handling
If the agent stops at the 4-call limit before the model gives a final text answer, should:
- A) Return empty string "" as the reply
- B) Return a default message like "I couldn't complete that request"
- C) Return the last tool result as text
- D) Other (please describe)

**Recommended:** A - Return empty string ""
**Reason:** The test expects `result.get("reply") or FINANCE_TEAM_REPLY`, and the return type says `reply: the model's final text ("" if it stopped at the limit without one)`.

[Answer]:b 

## Assumptions

1. **Case-insensitive matching:** Staff IDs can be typed as E012 or e012, so the guard will match both.

2. **State accumulation:** Each step (node) in the graph will append to lists (steps, tool_results) and sum up tokens, keeping all state changes inside nodes not edges.

3. **Tool execution:** When the model requests multiple tools in one response, we'll call all of them before going back to the model.

4. **Error handling:** If a tool call fails, we'll pass the error back to the model in the tool reply, and the model can decide how to respond.

5. **Conversation format:** We start with the user's message as a Content object and append the model's Content responses to maintain the conversation history for multi-turn reasoning.
