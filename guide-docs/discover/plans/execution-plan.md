# Execution Plan: Module 2 - RAG over the Finance Handbook

## Overview
Implement three functions to enable retrieval-augmented generation: split the handbook into searchable passages, find relevant passages by semantic similarity, and filter citations to only verified sources.

## Files to modify

### 1. `build_index.py` - Function: `split_into_rules()`
**Current state:** Function raises `NotImplementedError`  
**Change:** Implement the rule-splitting logic

**What it does:**
- Use `RULE_ID_PATTERN` regex to find all rule headings in the cleaned handbook text
- Extract rule_id and title from each regex match (groups 1 and 2)
- For each rule, extract text from after its heading to the start of the next heading (or end of file)
- Strip leading/trailing whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why this approach:** The regex pattern is already given and tested. Finding all matches first lets us calculate text boundaries correctly - each rule ends where the next begins.

### 2. `handbook_search.py` - Function: `search()`
**Current state:** Function raises `NotImplementedError`  
**Change:** Implement the semantic search

**What it does:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with the question embedding, requesting TOP_K results
- For each result from Chroma:
  - Extract metadata fields: rule_id, title, text, source
  - Calculate score as `max(0.0, min(1.0, 1 - distance))` where distance comes from Chroma
- Return list of passage dicts, each with: rule_id, title, text, source, score

**Why this approach:** Uses the given helpers as intended. Clamping the score handles floating-point edge cases. Chroma's query already returns results best-first.

### 3. `handbook_search.py` - Function: `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`  
**Change:** Implement citation filtering

**What it does:**
- Use the RULE_ID regex pattern (`\b[A-Z]+-\d{3}\b`) to find all rule IDs in the reply text
- Build a set of valid rule IDs from the passages list for fast lookup
- Iterate through the rule IDs found in the reply (in order of appearance)
- For each ID, check if it's in the valid set and not already added to the result
- Return the filtered list preserving first-appearance order

**Why this approach:** Plain Python as required. The set lookup is O(1) for checking validity. Tracking already-added IDs prevents duplicates while preserving order.

## Tests to run

### During development:
- `uv run pytest tests/test_module2.py -v` - Run after each function is complete

### Final verification (all must pass):
1. `uv run pytest tests/test_module2.py` - All tests pass, live test skipped
2. `uv run build_index.py` - Ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001 with valid sources only
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - No citation for FIN-099
5. `uv run check.py` - All checks pass

## What we will NOT do

- **No changes to given helpers:** `open_collection()`, `embed_question()`, the download, embedding or storage code remain untouched
- **No changes to handler.py or main.py:** The integration code is already written
- **No changes to test_module2.py:** Tests are locked
- **No new dependencies:** Everything needed (chromadb 1.5.9, google-genai, etc.) is already installed
- **No extra features:** Just the three functions as specified. Any improvements can be suggested at Finish.

## Work order

1. Implement `split_into_rules()` in build_index.py
2. Run the splitting tests to verify (tests 1-2 from test_module2.py)
3. Implement `search()` in handbook_search.py
4. Run the search tests to verify (tests 3-4 from test_module2.py)
5. Implement `found_rule_ids()` in handbook_search.py
6. Run the filtering tests to verify (tests 5-6 from test_module2.py)
7. Run full test suite and all success criteria checks

Each function is independent, so we can test incrementally. The functions are called in sequence: split → embed/store → search → filter, matching the RAG pipeline.
