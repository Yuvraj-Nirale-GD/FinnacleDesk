# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, should we include blank lines before the next rule's heading, or trim all trailing whitespace?

**A.** Strip all leading and trailing whitespace, including blank lines (cleanest)  
**B.** Keep one trailing newline  
**C.** Keep all blank lines between rules as they appear  
**D.** Other (please describe)

**Recommended:** A - Strip all leading and trailing whitespace  
**Why:** Makes the passages clean and consistent, easier to work with in the vector index.

[Answer]:A. execute it and just tell me how are we going to understand from ehrer the rules change if we stirp all the white space. If you are not sure or this will break somehow then just strip the white space but leave the blank line as it ease.

---

## Question 2: Handling partial handbook sections
If the handbook has content before the first rule (like the title and version line) or after the last rule, should that content be:

**A.** Ignored (only extract rules that match the pattern)  
**B.** Included as a separate "preamble" or "appendix" passage  
**C.** Attached to the first/last rule  
**D.** Other (please describe)

**Recommended:** A - Ignored  
**Why:** The tests expect exactly 12 rules, and non-rule content doesn't have a rule ID so it wouldn't be useful for citation.

[Answer]:A

---

## Question 3: Score clamping edge cases
When converting Chroma's cosine distance to a score (1 - distance), should we clamp negative values to 0?

**A.** Yes, clamp to [0, 1] range (handle any numerical edge cases)  
**B.** No, trust that cosine distance is always in [0, 2] range  
**C.** Raise an error if score is out of range  
**D.** Other (please describe)

**Recommended:** A - Clamp to [0, 1] range  
**Why:** Defensive programming; handles floating-point edge cases gracefully.

[Answer]:A

---

## Question 4: Rule ID extraction in found_rule_ids()
When scanning the reply for rule IDs, should we match case-insensitively (fin-001 matches FIN-001)?

**A.** Case-sensitive only (FIN-001, AUTO-001, etc. must be uppercase)  
**B.** Case-insensitive (fin-001 or FIN-001 both match)  
**C.** Normalize to uppercase before matching  
**D.** Other (please describe)

**Recommended:** A - Case-sensitive only  
**Why:** The handbook uses uppercase consistently, and Gemini is instructed to cite with proper rule IDs.

[Answer]:A

---

## Question 5: Duplicate rule IDs in reply
If a reply mentions the same rule ID multiple times (e.g., "FIN-001... and also FIN-001..."), should found_rule_ids() return:

**A.** Each ID only once, in order of first appearance  
**B.** Each ID as many times as it appears  
**C.** Each ID once, sorted alphabetically  
**D.** Other (please describe)

**Recommended:** A - Each ID only once, in order of first appearance  
**Why:** The docstring says "in the order the reply first names them", and duplicates don't add value for citation.

[Answer]:A

---

## Question 6: Empty search results
If Chroma returns fewer than TOP_K passages (which shouldn't happen with 12 rules, but could in testing), should search():

**A.** Return whatever passages Chroma found (could be 0 to TOP_K)  
**B.** Pad with empty passages to always return TOP_K  
**C.** Raise an error if fewer than TOP_K  
**D.** Other (please describe)

**Recommended:** A - Return whatever passages Chroma found  
**Why:** The test uses only 4 rules in the fake index, so we must handle fewer than TOP_K gracefully.

[Answer]:A

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **Rule ID pattern is fixed**: The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` will match all rule headings in the handbook after cleaning.

2. **Chroma distance metric**: The collection uses cosine distance (confirmed in build_index.py: `"hnsw:space": "cosine"`).

3. **One rule per ID**: Each rule ID appears exactly once in the handbook, so no need to handle duplicate rule IDs during splitting.

4. **Text encoding**: The handbook is UTF-8 (confirmed in build_index.py file operations).

5. **No nested headings**: Each rule section is flat (no sub-sections with their own headings that could interfere with boundary detection).

6. **Search order matters**: The order of passages returned by search() should be best-first by score, as the tests check that scores are sorted descending.

Please confirm these assumptions are correct, or let me know if any need adjustment.
