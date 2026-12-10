# Requirements Verification Questions: Module 3a

## Question 1: How should the tool handle an employee with no claims?
An employee exists in `employees.csv` but has no entries in `expense_claims.csv`.

A. Return an empty list `[]` **(Recommended)**  
B. Return an error message  
C. Return `null`  
D. Other (please describe)

**Why recommended:** The tests expect a list, and an empty list is valid JSON that the model can work with. Test `test_an_unknown_employee_gets_no_claims` confirms this.

[Answer]:A


## Question 2: Should the tool validate that the asker_id exists in employees.csv?
When an asker_id comes in, should we check that it's a real employee?

A. No, return an empty list if no claims match **(Recommended)**  
B. Yes, raise an error if the employee doesn't exist  
C. Yes, but log a warning and return an empty list  
D. Other (please describe)

**Why recommended:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list for `E999`, which isn't in the employee file. This keeps the tool simple and doesn't expose which employee IDs exist.

[Answer]:A


## Question 3: Which date field should determine "newest first" sorting?
The claims have both `expense_date` (when the expense happened) and `submitted_on` (when it was submitted).

A. Sort by `submitted_on`, newest first  
B. Sort by `expense_date`, newest first **(Recommended)**  
C. Sort by `claim_id`, highest first  
D. Other (please describe)

**Why recommended:** `expense_date` is when the expense actually happened, which is what matters for "my recent expenses." The test `test_claims_come_newest_first` expects EXP-0031 before EXP-0027 for E012, and EXP-0031 has expense_date 2026-12-02 while EXP-0027 has expense_date 2026-11-20.

[Answer]:B


## Question 4: How should amounts be returned?
The CSV has amounts as plain numbers (650, 900, etc.).

A. Return as numbers (integers or floats) in the JSON **(Recommended)**  
B. Return as strings with "rupees" label  
C. Return as formatted strings with commas  
D. Other (please describe)

**Why recommended:** JSON numbers are easier for the model to work with (sum, compare). The tool's description will say they are in rupees, so the label is in the metadata, not in every value.

[Answer]:A


## Question 5: Should the tool log each call?
Like `search_handbook` logs who called it.

A. Yes, log asker_id to stderr at INFO level **(Recommended)**  
B. Yes, log asker_id and claim count  
C. No logging  
D. Other (please describe)

**Why recommended:** Following the pattern of `search_handbook`, logging helps with debugging and audit trails without breaking the MCP protocol (which uses stdout).

[Answer]:A


## Assumptions

1. **CSV file location**: The claims file is at `data/expense_claims.csv` relative to the project root (where `server.py` runs).

2. **CSV format is stable**: The CSV has the exact columns shown in the test: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

3. **Date formats**: Dates in the CSV are YYYY-MM-DD and will be returned in that format.

4. **Empty Pydantic model**: An empty Pydantic model with no fields is the correct way to signal "no inputs" to the MCP framework and the model.

5. **Context parameter**: Adding `ctx: Context` as a parameter gives access to `ctx.request_context.meta.asker_id`, following the same pattern as `search_handbook`.

6. **Error handling for missing asker**: If `asker_id` is `None`, the tool will raise a clear error before attempting to read the CSV, to fail fast and securely.
