# Code Generation Plan: Module 3a

## Steps

### 1. Import the csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` with the other imports
- [x] Add `from pathlib import Path` for file path handling

**Why:** We need to read and parse the CSV file, and Python's built-in `csv` module is the standard tool for this.

### 2. Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` Pydantic model class with no fields after the existing `SearchHandbookInput` model

**Why:** An empty Pydantic model enforces that the tool accepts zero inputs, so the AI model has no parameter where it could name an employee. This is a key security guardrail.

### 3. Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write the docstring describing what the tool returns, each field and format, and that it takes no input

**Why:** The `@mcp.tool()` decorator registers the function as an MCP tool. The `ctx: Context` parameter gives access to `request_context.meta`. The docstring is what the AI model sees, so it must be complete and accurate.

### 4. Read the asker_id from meta
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker comes from the system (mcp_runtime.py), never from the model. Using `getattr()` safely handles the case where meta might not have an asker_id. Logging follows the pattern of `search_handbook`.

### 5. Validate that asker_id exists
- [x] Add check: `if asker_id is None: raise ValueError("No asker_id in request meta")`

**Why:** This fails fast before reading any data. The error message clearly states what's missing, satisfying the requirement that calls with no asker must fail with an error that says so.

### 6. Read and parse the CSV file
- [x] Build the file path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read the CSV using `csv.DictReader`
- [x] Store all rows in a list

**Why:** `Path(__file__).parent.parent` goes from `finnacle_mcp_server/server.py` up to the project root, then into `data/`. `csv.DictReader` parses each row as a dictionary with column names as keys, making it easy to filter and build JSON.

### 7. Filter claims for the asker
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`

**Why:** This is the core security requirement: an employee sees only their own claims. Exact string match prevents any fuzzy matching or data leakage.

### 8. Sort claims by expense_date, newest first
- [x] Sort the filtered list by `expense_date` in descending order (newest first)

**Why:** The requirement states claims come newest first by expense_date. Users want to see their most recent expenses at the top.

### 9. Build the JSON response
- [x] Convert each claim row to a dictionary with the eight required fields
- [x] Convert the `amount` field from string to float or int
- [x] Return `json.dumps(claims, ensure_ascii=False)`

**Why:** The tool must return a JSON string. Each claim needs `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as number), `status`, `decided_by`, `submitted_on`. The `ensure_ascii=False` flag allows Unicode characters in vendor names.

### 10. Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass

**Why:** The tests verify all requirements: tool exists, returns only asker's claims, sorted correctly, has the right fields, takes no inputs, refuses calls with no asker, handles unknown employees.

### 11. Run the tool checks
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order

**Why:** These manual checks verify the tool works through the full MCP runtime path with real asker_id values.

### 12. Run the code quality check
- [x] Run `uv run check.py` and verify every line passes

**Why:** This verifies code style, security patterns, and project conventions.
