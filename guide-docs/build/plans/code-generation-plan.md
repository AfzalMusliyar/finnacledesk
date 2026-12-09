# Code Generation Plan: Module 2

## Steps

### Function 1: split_into_rules() in build_index.py

- [x] **Step 1.1:** Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] **Step 1.2:** Extract each match's position (`.start()`, `.end()`), rule_id (group 1), and title (group 2)
- [x] **Step 1.3:** For each rule, determine where its text ends (at the next heading's start, or end of text for the last rule)
- [x] **Step 1.4:** Extract the text slice, strip whitespace
- [x] **Step 1.5:** Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] **Step 1.6:** Append dict with rule_id, title, text, full_content to results list
- [x] **Step 1.7:** Return the list of rule dicts

### Function 2: search() in handbook_search.py

- [x] **Step 2.1:** Call `embed_question(question)` to get the question vector
- [x] **Step 2.2:** Call `open_collection()` to get the Chroma collection
- [x] **Step 2.3:** Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get results
- [x] **Step 2.4:** Extract ids, distances, and metadatas from the query result
- [x] **Step 2.5:** For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- [x] **Step 2.6:** Build passage dict with metadata fields (rule_id, title, text, source) plus score
- [x] **Step 2.7:** Return the list of passage dicts (already in best-first order from Chroma)

### Function 3: found_rule_ids() in handbook_search.py

- [x] **Step 3.1:** Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] **Step 3.2:** Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] **Step 3.3:** Filter the reply's IDs to keep only those in the passages set, preserving order
- [x] **Step 3.4:** Remove duplicates while keeping first occurrence order
- [x] **Step 3.5:** Return the filtered list

### Testing

- [x] **Step 4.1:** Run `uv run pytest tests/test_module2.py` to verify all unit tests pass
- [x] **Step 4.2:** Run `uv run build_index.py` to build the index and verify it ends with "Rules indexed: 12"
- [x] **Step 4.3:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] **Step 4.4:** Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] **Step 4.5:** Run `uv run check.py` to verify code quality checks pass
