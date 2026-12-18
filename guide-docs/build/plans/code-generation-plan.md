# Code Generation Plan: Module 2 - RAG Functions

## Step 1: Implement split_into_rules() in build_index.py
- [x] Remove the `raise NotImplementedError()` line
- [x] Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- [x] Convert matches to a list to get heading positions
- [x] Loop through matches with index to calculate text boundaries
- [x] For each rule:
  - [x] Extract rule_id from match.group(1) and title from match.group(2)
  - [x] Find text start position: match.end() (after the heading)
  - [x] Find text end position: start of next heading, or len(text) if last rule
  - [x] Extract and strip text from text[start:end]
  - [x] Build full_content as f"{rule_id} {title}\n\n{text}"
  - [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the results list
- [x] Test with: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Test with: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement search() in handbook_search.py
- [x] Remove the `raise NotImplementedError()` line
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the collection
- [x] Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract results from the query response (ids, distances, metadatas)
- [x] Loop through results and build passage dicts:
  - [x] Get metadata for this result
  - [x] Calculate score as max(0.0, min(1.0, 1 - distance))
  - [x] Build dict with rule_id, title, text, source from metadata, plus score
  - [x] Append to passages list
- [x] Return passages list
- [x] Test with: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Test with: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Remove the `raise NotImplementedError()` line
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create empty result list and a set to track already-added IDs
- [x] Loop through found IDs in order:
  - [x] Check if ID is in valid set and not in already-added set
  - [x] If yes, append to result list and add to already-added set
- [x] Return result list
- [x] Test with: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Test with: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run full test suite
- [x] Run all tests: `uv run pytest tests/test_module2.py -v`
- [x] Verify all 6 tests pass (live test should be skipped)
- [x] Check the summary line shows "passed"

## Step 5: Build the index
- [x] Run: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Test with real queries
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in reply appear in citations
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations

## Step 7: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify all lines show PASS
- [x] Fix any issues if checks fail

## Step 8: Write test report
- [x] Document test results with actual output
- [x] Confirm all success criteria met
- [x] Save to guide-docs/build/test-report.md
