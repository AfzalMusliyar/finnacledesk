# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's memory. The desk searches the handbook for the closest rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources. This makes answers checkable: a finance team member can verify every citation.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into 12 individual rules, each identified by its rule ID (e.g., FIN-001, FIN-003). Each rule is a passage with:
- **rule_id:** The identifier (e.g., FIN-001)
- **title:** The rule's title (e.g., "Meals")
- **text:** The rule's content, from the end of its heading to the start of the next heading
- **full_content:** `"{rule_id} {title}\n\n{text}"` — this is what gets embedded

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that 12 rules are extracted, each with a valid rule ID. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text contains "2,500" (its meal limit) and doesn't contain "FIN-003" (the next rule's ID).

### FR2: Search by meaning, return closest passages
Given a question, return the TOP_K (5) handbook passages closest by meaning, best match first. Each passage includes:
- The rule's metadata (rule_id, title, text, source)
- A **score** from 0 to 1, calculated as `1 - cosine_distance`, where 1 means nearly identical meaning and 0 means unrelated

The search uses embeddings: the question is turned into a vector, compared against the stored rule vectors using cosine similarity.

**Test:** `test_the_closest_rule_comes_first()` uses a fake embedder that points at FIN-003, and checks FIN-003 comes first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies passages are sorted by score (descending) and each has all required fields.

### FR3: Show only real rule IDs as sources
When Gemini's reply cites rule IDs, only those that the search actually found are shown as sources. If the reply mentions FIN-099 (a made-up rule) but the search only found FIN-001 and FIN-003, then only FIN-001 and FIN-003 can be sources. The IDs are returned in the order the reply first names them.

This prevents hallucinated rules from appearing as citations, ensuring every source is verifiable in the handbook.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 (mentioned in the reply but not in passages) is excluded, while FIN-001 (found by search) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full flow and verifies that FIN-099 is not in the response's citations.

## Guardrails

### G1: No rule swallowing
A rule's text must stop at the next heading. If FIN-001's text continued past FIN-003's heading, it would swallow FIN-003's content, making FIN-003 unsearchable.

**Enforcement:** The splitting regex (`RULE_ID_PATTERN`) finds all headings. For each rule, the text is extracted from the end of its heading to the start of the next heading (or end of file for the last rule).

### G2: Only verified sources shown
A rule ID not found by the search must never appear as a citation, even if Gemini names it in the reply.

**Enforcement:** `found_rule_ids()` filters the reply's mentioned IDs against the passages' rule_ids. Only IDs present in `passages` are returned. Handler.py uses this list to build the citations.

### G3: Score bounded correctly
Chroma returns cosine distance (0 to 2 for normalized vectors). The score shown to users must be 0 to 1, with 1 meaning best match.

**Enforcement:** `search()` calculates `score = max(0.0, min(1.0, 1 - distance))` to clamp the result between 0 and 1.

## What We Will Not Do

- Change the given helpers (`open_collection()`, `embed_question()`, the download or embedding logic)
- Modify `handler.py`, `main.py`, or the UI
- Change the locked test file `tests/test_module2.py`
- Add new dependencies or change `chromadb` from version 1.5.9
- Build a UI for showing citations (Module 1's chat page already does this)

## Testing Strategy

- **Unit tests:** `tests/test_module2.py` (locked) verifies each function in isolation with fake data and the saved handbook
- **Integration test:** `uv run build_index.py` must end with "Rules indexed: 12"
- **End-to-end tests:** `ask.py` commands verify real questions get correct citations
- **Code quality:** `uv run check.py` checks linting and formatting
