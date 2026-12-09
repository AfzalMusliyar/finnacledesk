# Requirements Verification Questions: Module 2

## Question 1: Rule text boundaries

When splitting the handbook, where should each rule's text end?

**Options:**
- A: At the next rule's heading (e.g., FIN-001's text stops when FIN-003 starts)
- B: At the next section heading (###)
- C: At the end of the paragraph after the rule heading
- D: Other (please describe)

**Recommended:** A — The module prompt says "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one."

[Answer]:A

---

## Question 2: Score calculation from Chroma distance

Chroma returns a cosine distance (0 means identical, larger means more different). How should we turn this into a score where 1 = best match?

**Options:**
- A: score = 1 - distance (keep between 0 and 1)
- B: score = 1 / (1 + distance)
- C: score = distance (use it directly)
- D: Other (please describe)

**Recommended:** A — The module prompt says "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1."

[Answer]:A

---

## Question 3: Found rule IDs ordering

When a reply mentions several rule IDs, in what order should `found_rule_ids()` return them?

**Options:**
- A: In the order the reply first names them (FIN-001 before FIN-003 if the reply says "FIN-001... later FIN-003")
- B: In handbook order (FIN-001, FIN-003, FIN-004...)
- C: In search result order (highest scoring passage first)
- D: Other (please describe)

**Recommended:** A — The module prompt says "in the order the reply first names them."

[Answer]:A

---

## Question 4: Made-up rule IDs

If Gemini's reply mentions FIN-099, which the search never found, should it appear in the citations?

**Options:**
- A: Never — only IDs from the search results are shown as sources
- B: Yes, but marked as "not found"
- C: Yes, with a note saying it may not exist
- D: Other (please describe)

**Recommended:** A — The module prompt says "A rule ID that Gemini makes up, such as FIN-099, must never appear as a source" and "An ID the search didn't find is never returned."

[Answer]:A

---

## Question 5: Number of passages to return

How many passages should `search()` return?

**Options:**
- A: TOP_K (the constant defined as 5 in handbook_search.py)
- B: All passages with score above a threshold (e.g., 0.7)
- C: All 12 rules, sorted by score
- D: Other (please describe)

**Recommended:** A — The docstring says "Return the TOP_K handbook passages closest to the question" and TOP_K is already defined as 5.

[Answer]:A

---

## Assumptions

1. **Rule ID pattern is given:** We use the existing `RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*')` in build_index.py without changing it.

2. **Chroma collection settings are fixed:** The collection uses cosine distance (already set up in the given code).

3. **Embedding is handled by given helpers:** We use `embed_question()` for queries and don't change how passages were embedded.

4. **No AI call in found_rule_ids():** This is plain Python string matching using the RULE_ID regex pattern.

5. **Handler integration is complete:** handler.py already calls these functions and displays the results; we only fill the three function bodies.
