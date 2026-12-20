# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The system has four main parts: a FastAPI web server (main.py) that serves the chat interface, a handler (handler.py) that orchestrates message processing, an AI agent (agent.py) that uses LangGraph to decide which tools to call, and an MCP server (finnacle_mcp_server/server.py) that provides tools like search_handbook and get_my_expense_claims. This separation keeps concerns distinct: the web layer handles HTTP, the handler manages business logic like guard checks and receipt flows, the agent handles AI tool orchestration with a maximum of 4 AI calls to prevent infinite loops, and the MCP server isolates tool execution. I wouldn't add more parts because the current structure already provides clear boundaries - adding more would increase complexity without meaningful benefit.

2. 
The handbook search in handbook_search.py uses vector similarity to find relevant rules and returns passages with rule IDs like FIN-001, along with similarity scores between 0 and 1. The handler's _add_citations() function in handler.py extracts rule IDs that the AI actually cited in its reply using the RULE_ID regex pattern (line 19: `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")`), then marks confidence as "verified" if the best match has a score of 0.7 or higher, "partial" for lower scores, or "unsure" if the AI cites no rules from the search results. The system prevents hallucinated rule IDs by only showing citations for rules that were actually returned by the search, ensuring the AI can't make up rule references.

3. 
The agent cannot access other employees' data because the get_my_expense_claims tool in finnacle_mcp_server/server.py takes no employee ID input (enforced by the NoInput model with `extra="forbid"`), and instead reads asker_id from the request context which the desk controls, never the AI. The guard.py runs before any AI call and uses regex pattern matching (`STAFF_ID = re.compile(r"\b[Ee]\d{3,4}\b")`) to refuse messages that mention other employees' IDs, preventing injection attacks. The agent is limited to 4 AI calls maximum (MAX_AI_CALLS = 4 in agent.py line 18) to prevent runaway loops, and the claim decision in claim_decision.py and claim_rules.py runs entirely in code with no AI involvement - the AI only reads receipts but never decides approvals or rejections.

4. 
The gemini_client.py file implements exponential backoff using the tenacity library with @retry decorator (line 24-28): it makes 3 attempts with waits of 1 second, 2 seconds, then 4 seconds before giving up. If all retries fail, it raises a GeminiAPIError with a user-friendly message, which handler.py catches and converts to "Sorry, something went wrong on my side. Please try again." shown to the user. The retry logic was verified in Module 1's done checks by temporarily disconnecting Wi-Fi to simulate API failures and confirming the desk tried three times with growing delays before apologizing.

5.
The system uses only made-up employee and claims data from data/employees.csv and data/expense_claims.csv - no real personal information. API keys are stored in the .env file (never committed to git per .gitignore) and accessed via environment variables in gemini_client.py and other modules. The asker's identity is never taken from their message text; instead, handler.py receives it from the web server's /api/chat endpoint which gets employee_id from a trusted UI dropdown, and passes it to the MCP tools via the _meta field (mcp_runtime.py line 68-69) which the model cannot see or manipulate, preventing privilege escalation.

6. 
The handbook search in handbook_search.py uses vector embeddings with ChromaDB to compare semantic similarity rather than keyword matching, returning the top-k (5) most relevant passages, which allows finding "meal expense limits" even when the user asks about "dinner costs." The rule ID check at the end of the search uses a Python set to verify cited rule IDs in O(1) time per lookup regardless of how many rules exist. The duplicate claim check in claim_rules.py (line 25-26) builds a set of normalized (vendor, date) tuples from the employee's earlier claims using a helper function that lowercases and collapses whitespace, making each duplicate check a constant-time set membership test. The agent uses a LangGraph StateGraph with a fixed graph structure (model node → route edge → tools node or END) that cannot loop infinitely because the route function in agent.py enforces MAX_AI_CALLS limit.

7.
Looking at the usage metadata in handler.py, a typical handbook question makes 1-2 AI calls with around 500-1500 input tokens and 100-400 output tokens, taking 1-3 seconds total (the exact numbers appear under each reply's "steps" section). Module 3b's agent can make up to 4 AI calls if the model needs multiple tool calls, roughly doubling or tripling the cost and latency. Receipt reading in Module 4 uses Gemini's vision capability which costs more tokens (typically 2000-3000 total tokens) and takes 2-4 seconds. The LangSmith dashboard shows the exact token counts and costs per call - for example, Gemini Flash costs approximately $0.075 per million input tokens and $0.30 per million output tokens, making a typical question cost a fraction of a cent.

8.
I built the complete FinnacleDesk system across modules 1-5, as shown by Git tags module-1 through module-4 and commits visible in `git log`. In Module 1 I implemented gemini_client.py with retry logic and LangSmith tracing. Module 2 added handbook_search.py with vector embeddings and the citation confidence system in handler.py. Module 3a added the get_my_expense_claims tool, Module 3b built guard.py and agent.py with the LangGraph workflow. Module 4 implemented claim_rules.py which decides claims using a decision table from rule_card.csv. Module 5 added links.py with HMAC-SHA256 signatures and exactly-once approval processing. I worked with Kiro throughout, whose recommendations are documented in guide-history folders for each module - for instance, in Module 3b Kiro suggested using LangGraph's conditional edges which I accepted because it made the control flow explicit and testable, but I rejected Kiro's suggestion to add caching for handbook searches because the added complexity wasn't justified for this scale.
