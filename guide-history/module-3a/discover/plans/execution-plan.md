# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where tools are declared with the `@mcp.tool()` decorator. The module's scope is to add one tool to this file.

**How:**
- Create an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Write the tool function `get_my_expense_claims` with signature `(ctx: Context) -> str`
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Raise `ValueError` if `asker_id` is `None`
- Read and parse `data/expense_claims.csv` using Python's `csv` module
- Filter rows where `employee_id` equals `asker_id`
- Sort by `expense_date` descending (newest first)
- Return JSON string with the list of claim objects
- Log the call to stderr at INFO level

## Files Not Changed

The following given files stay as they are:
- `handler.py` (the desk's message handler; this module only adds the tool, Module 3b integrates it)
- `mcp_runtime.py` (already passes `asker_id` in `_meta`)
- `tests/test_module3a.py` (locked test file)
- `data/expense_claims.csv` (given data)
- `data/employees.csv` (given data)
- `pyproject.toml` (mcp 1.30.0 already pinned)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` — verifies all requirements
2. **Tool check as E017:** `uv run tools_check.py --as E017` — should list only EXP-0033
3. **Tool check as E012:** `uv run tools_check.py --as E012` — should list EXP-0031 and EXP-0027 in that order
4. **Code quality:** `uv run check.py` — verifies code style and safety

## What This Plan Does Not Include

- Creating a new test file (not required; the locked tests cover all requirements)
- Validating employee IDs against `employees.csv` (out of scope per requirements)
- Caching CSV data (reads fresh on every call)
- Adding pagination or filtering options (returns all claims for the asker)
- Building the agent that decides when to call this tool (that's Module 3b)

## Work Summary

This is one unit of work: add one tool function to one file. The tool reads a CSV, filters and sorts the data, and returns JSON. The work follows the exact pattern of the existing `search_handbook` tool for structure, context handling, and logging.
