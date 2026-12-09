# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py` - Fill `split_into_rules()`
**What:** Parse the cleaned handbook text to extract 12 rules, each with rule_id, title, text, and full_content.

**How:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., "### FIN-001 Meals")
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the heading to the start of the next heading (or end of file)
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts in handbook order

**Why this works:** The regex finds exact heading positions. By taking text between consecutive headings, each rule gets its own content without swallowing the next rule.

### 2. `handbook_search.py` - Fill `search()`
**What:** Return the TOP_K (5) closest handbook passages to a question, best match first, each with a score.

**How:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to find closest passages
- For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- Build a dict for each passage with rule_id, title, text, source (from metadata) and score
- Return the list sorted by score descending (best first)

**Why this works:** Chroma's query() finds the closest vectors using cosine distance. Converting distance to score (1 - distance) makes higher scores mean better matches, which is intuitive for users.

### 3. `handbook_search.py` - Fill `found_rule_ids()`
**What:** Return the rule IDs the reply mentions that the search actually found, in the order the reply first names them.

**How:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter the reply's IDs to keep only those in the passages set
- Remove duplicates while preserving order (use a dict or manual loop)
- Return the filtered list

**Why this works:** Regex finds all rule IDs in the reply. Filtering against the passages set ensures we never return a made-up ID like FIN-099. Preserving order means citations appear in the same sequence as the reply mentions them.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - Verifies splitting creates 12 rules with correct structure
   - Checks search returns passages sorted by score
   - Confirms only found rule IDs are kept

2. **Integration test:** `uv run build_index.py`
   - Downloads handbook (or uses saved copy)
   - Splits into rules
   - Embeds and stores in Chroma
   - Should end with "Rules indexed: 12"

3. **End-to-end tests:**
   - `uv run ask.py "What is my meal limit?" --as E012` → should cite FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` → should show no citation for FIN-099

4. **Code quality:** `uv run check.py` → all checks pass

## What We Will Not Do

- **Not changing:** handler.py (already integrates the functions), main.py, ui/, the locked test file
- **Not changing:** Given helpers in build_index.py (download, clean, embed, store) and handbook_search.py (open_collection, embed_question)
- **Not adding:** New dependencies, different Chroma version, UI changes, additional features beyond the three functions

## Work Units

This module is **one unit of work**: three simple functions that together enable RAG. All three must work for any test to pass, so they'll be written and tested together in the Code and Test Run stage.
