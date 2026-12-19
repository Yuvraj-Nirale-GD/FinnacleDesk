# Requirements: Module 2 - RAG over the Finance Handbook

## Goal
Enable FinnacleDesk to answer Finance policy questions from the company handbook instead of from Gemini's memory, with verified sources that the Finance team can audit. Only rule IDs that the search actually found are shown as sources.

## Functional Requirements

### FR1: Split handbook into searchable passages
The system must parse the Finance handbook and extract 12 individual rules, each identified by its rule ID (e.g., FIN-001, AUTO-001).

**What it does:** The `split_into_rules()` function uses the given regex pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` to find rule headings. For each match, it extracts:
- `rule_id`: The identifier (group 1, e.g., "FIN-001")
- `title`: The rule name (group 2, e.g., "Meals")
- `text`: Everything from after the heading to the start of the next heading (or end of file), with leading/trailing whitespace stripped
- `full_content`: The formatted string `"{rule_id} {title}\n\n{text}"` that gets embedded

**How it's tested:** `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are extracted. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" (from its own text) but not "FIN-003" (which would indicate it swallowed the next rule).

### FR2: Find relevant handbook passages by semantic similarity
The system must find the TOP_K (5) most relevant handbook passages for a user's question, ranked by how closely they match the question's meaning.

**What it does:** The `search()` function:
1. Converts the question to a vector using `embed_question()` (Gemini embedding with RETRIEVAL_QUERY task type)
2. Opens the ChromaDB collection using `open_collection()`
3. Queries the collection with the question vector
4. For each result, calculates a similarity score: `max(0.0, min(1.0, 1 - cosine_distance))`
5. Returns up to TOP_K passages, best-first, each with rule_id, title, text, source (from metadata), and score

**How it's tested:** `test_the_closest_rule_comes_first()` uses a fake embedder and verifies FIN-003 ranks first with a score > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms scores are descending and in [0,1] range.

### FR3: Show only verified sources
The system must display as sources only the rule IDs that both (a) the search found AND (b) the AI reply mentions, preventing hallucinated rule IDs like FIN-099 from appearing.

**What it does:** The `found_rule_ids()` function:
1. Scans the reply text for all rule IDs matching the pattern `\b[A-Z]+-\d{3}\b` (case-sensitive)
2. Checks each found ID against the passages list
3. Returns only IDs that appear in the search results, in the order they first appear in the reply, with no duplicates

**How it's tested:** `test_only_rule_ids_the_search_found_are_kept()` verifies that when a reply mentions FIN-099 and FIN-001, but only FIN-001 was in the search results, the function returns only ["FIN-001"]. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms the full integration: when the AI mentions FIN-099, it doesn't appear in the citations.

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite rule IDs that don't exist (e.g., FIN-099) or weren't in the search results.  
**Prevention:** The `found_rule_ids()` function acts as a filter. It cross-references every rule ID in the reply against the actual passages the search returned. Only matching IDs are passed to the UI.  
**Enforcement:** The test `test_a_made_up_rule_is_never_shown_as_a_source()` explicitly checks that FIN-099 (which isn't in the handbook) never appears in citations.

### G2: Complete rule text extraction
**Risk:** A rule might swallow the next rule's content if text boundaries aren't detected correctly.  
**Prevention:** We use regex to find all heading positions first, then extract text between consecutive headings. Each rule's text explicitly stops at the next `###` heading.  
**Enforcement:** The test `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains "2,500" (its own content) but not "FIN-003" (the next rule's ID).

### G3: Accurate similarity scoring
**Risk:** Incorrect score calculation could rank irrelevant passages first or produce scores outside [0,1].  
**Prevention:** Score is computed as `max(0.0, min(1.0, 1 - distance))`, clamping to [0,1] to handle any floating-point edge cases.  
**Enforcement:** The test `test_passages_are_best_first_with_all_their_fields()` verifies scores are descending and all within [0.0, 1.0].

### G4: No modification of given code
**Risk:** Accidentally changing the download, embedding, or collection setup could break Module 1 or the index.  
**Prevention:** Only three functions are implemented: `split_into_rules()`, `search()`, and `found_rule_ids()`. All other code remains untouched.  
**Enforcement:** The module checklist explicitly lists which files can change. The locked test file `test_module2.py` cannot be modified.

## Success Criteria

The module passes when all five success criteria from the prompt are met:

1. **Tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped)
2. **Index builds:** `uv run build_index.py` outputs "Rules indexed: 12"
3. **Real query works:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, with only real rule IDs in citations
4. **Hallucination blocked:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. **Code quality:** `uv run check.py` passes all checks (style, imports, type hints)
