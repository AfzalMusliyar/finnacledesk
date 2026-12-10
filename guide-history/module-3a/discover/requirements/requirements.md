# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a secure tool to the MCP server that lets an employee see their own expense claims. The tool reads who is asking from the system (the request's `_meta`), never from the AI model, so the model cannot request another employee's data.

## Functional Requirements

### FR1: Tool declaration and inputs
The tool is named `get_my_expense_claims`. It accepts zero inputs. An empty Pydantic model enforces this, so the AI model has no parameter where it could name an employee. The tool receives `ctx: Context` to read who is asking.

**Test:** The test `test_the_tool_takes_no_inputs` checks that the tool's input schema has no properties.

### FR2: Reading the asker
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None`, the tool raises an error that says the asker is missing.

**Test:** The test `test_a_call_with_no_asker_is_refused` calls the tool with no meta and expects `isError` to be true and the error message to mention "asker".

### FR3: Loading expense claims
The tool reads `data/expense_claims.csv` and filters rows where `employee_id` matches the asker. If the asker has no claims, it returns an empty list.

**Test:** The test `test_an_unknown_employee_gets_no_claims` expects `[]` for employee ID `E999`.

### FR4: Returning only the asker's claims
The tool returns only claims where `employee_id` equals `asker_id`. It never returns another employee's data.

**Test:** The test `test_an_employee_sees_only_their_own_claims` checks that employee E017 sees only claim EXP-0033. The test `test_claims_come_newest_first` checks that E012 sees only their own two claims.

### FR5: Sorting by expense date
Claims are sorted by `expense_date`, newest first (descending order).

**Test:** The test `test_claims_come_newest_first` expects E012's claims in the order EXP-0031 (expense_date 2026-12-02), then EXP-0027 (expense_date 2026-11-20).

### FR6: Response format
The tool returns a JSON list. Each claim is an object with these fields:
- `claim_id`: string
- `employee_id`: string
- `expense_date`: string in YYYY-MM-DD format
- `vendor`: string
- `category`: string
- `amount`: number (rupees)
- `status`: string
- `decided_by`: string (empty if pending)
- `submitted_on`: string in YYYY-MM-DD format

**Test:** The test `test_each_claim_has_the_described_fields` checks that the claim for E017 has all eight fields and that `expense_date` is in the expected format.

### FR7: Tool description
The tool's docstring describes what it returns, each field and its format, and states that it takes no input. This description is what the AI model sees.

**Test:** Manual review of the docstring during code review.

### FR8: Logging
The tool logs the asker's ID to stderr at INFO level, following the pattern of `search_handbook`.

**Test:** Logs can be checked by running the tool and observing stderr output.

## Guardrails

### G1: No employee ID in arguments
The tool has zero input parameters. The AI model writes a tool's arguments, so giving it no way to specify an employee ID prevents it from requesting someone else's data.

**How enforced:** An empty Pydantic model (no fields) is used as the input schema. The MCP framework and FastMCP validate this.

**Test:** The test `test_the_tool_takes_no_inputs` verifies the input schema has no properties.

### G2: Asker from system only
The asker's identity comes from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. The model never sees or controls this value.

**How enforced:** The tool reads `asker_id` from `meta` using `getattr()`. The MCP protocol separates `arguments` (from the model) and `meta` (from the calling system).

**Test:** The architecture itself enforces this. The test `test_an_employee_sees_only_their_own_claims` confirms that filtering by `asker_id` works correctly.

### G3: Refuse calls with no asker
If `asker_id` is `None`, the tool raises a clear error before reading any data. This fails fast and prevents any data leakage.

**How enforced:** An `if asker_id is None: raise ValueError(...)` check at the start of the tool function.

**Test:** The test `test_a_call_with_no_asker_is_refused` expects an error when `asker_id` is missing.

### G4: Filter by exact match
The tool filters claims with `employee_id == asker_id`, an exact string match. No fuzzy matching or pattern matching that could leak data.

**How enforced:** Python's equality operator on the filtered data.

**Test:** The tests `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` both verify that only exact matches are returned.

## Out of Scope
- Validating that `asker_id` exists in `employees.csv` (returns empty list if unknown)
- Filtering claims by date range, status, or category (returns all of the asker's claims)
- Pagination or limits (returns all claims for the asker)
- Caching (reads the CSV on every call)
