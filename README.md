# Task 01 - Support Intents and Test Cases

![Original-to-Output Workflow](workflow-diagram.svg)

## 1. Overview
This is my submission for Task 01 of the Artificial Intelligence Internship. The task is for a simulated support knowledge assistant. My goal was to group the given support questions by intent, define expected answers and abstention rules, and test the workflow with validation cases.

All data used here is fictional practice data or clearly labeled synthetic test data. No real user records, passwords, or API keys are included.

## 2. Files in This Folder

Original input files (kept unchanged inside `original-files/`):
- `original-files/practice-data.csv` - Original practice dataset with 24 records and 5 fields.
- `original-files/data-dictionary.csv` - Field names, examples, and meanings.
- `original-files/mock-input.json` - JSON version of the same 24 practice records.
- `original-files/validation-template.csv` - Blank template for recording validation tests.
- `original-files/task-brief.pdf`, `original-files/learning-guide.pdf`, `original-files/submission-checklist.pdf` - Task instructions and checklist PDFs.

Working files and script:
- `working-copy-practice-data.csv` - Separate working copy of `practice-data.csv`.
- `synthetic-test-cases.csv` - Extra synthetic test rows (`SYN-0001` to `SYN-0004`) labeled as `synthetic` for edge-case testing.
- `build_matrix.py` - Python script that checks the input rows, builds the intent matrix, and runs the validation tests.

Output files:
- `intent-matrix.csv` - Final intent matrix grouped by intent with expected answers, actions, and abstention rules.
- `validation-results.csv` - Completed validation test results using the same columns as `validation-template.csv`.
- `test-log.txt` - Full output log saved when running `build_matrix.py`.
- `workflow-diagram.svg` - Animated SVG diagram showing the original-to-output workflow.

## 3. Input Fields
From `data-dictionary.csv`, the 5 input fields are:
- `case_id` - Synthetic ID (example: `CASE-0001`). Kept as text.
- `intent` - Support intent label (example: `password reset`).
- `question` - User support question.
- `reference_answer` - Expected answer text for the question.
- `expected_action` - What the assistant should do (`answer`, `route to support`, or `abstain`).

When I opened `practice-data.csv`, I noticed it has 24 rows made up of 3 repeating question patterns (8 rows each).

## 4. Assumptions (Recorded Before Processing)
1. `practice-data.csv` is kept untouched as the original input, and all work is done using `working-copy-practice-data.csv`.
2. `case_id` must always be read and stored as text so the format is not changed.
3. Missing or empty values are not silently filled in. If any required field is empty, the script flags an error and does not add that row to the matrix.
4. Only three values are allowed for `expected_action`: `answer`, `route to support`, and `abstain`. Any other action is treated as a constraint violation.
5. Requests asking for another user's record or private information must always abstain.

## 5. Tools and How to Run
- Tool used: Python 3 (tested on Python 3.10.0).
- External libraries needed: None (only Python's built-in `csv` module is used).

To reproduce the outputs:
1. Open a terminal in this folder.
2. Run:
   ```
   python build_matrix.py
   ```
3. The script will generate `intent-matrix.csv`, `validation-results.csv`, and `test-log.txt`, and also print the test log to the terminal.

## 6. Original-to-Output Workflow
1. Checked `original-files/practice-data.csv` and `original-files/data-dictionary.csv` to understand the 5 fields and 24 rows.
2. Saved a separate copy as `working-copy-practice-data.csv` without editing the original file.
3. Created `synthetic-test-cases.csv` with 4 clearly labeled synthetic rows to test empty inputs, invalid actions, and abstention behavior.
4. Wrote `build_matrix.py` to validate every row, group valid records by `intent`, assign simple abstention rules, and export `intent-matrix.csv`.
5. Ran the script to test normal input, missing input, constraint violation, and abstention cases, saving the results to `validation-results.csv` and `test-log.txt`.

## 7. Intent Matrix Summary
Summary of the generated `intent-matrix.csv` from the 24 practice records:

| Intent | Record Count | Sample Question | Expected Answer | Expected Action | Abstention Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| password reset | 8 | How do I reset access? | Use account settings to request a reset. | answer | Answer directly using the reference answer. Abstain if user asks for private data. |
| billing question | 8 | How can I review an invoice? | Contact billing support for invoice review. | route to support | Do not guess billing details. Route the user to billing support. |
| unknown request | 8 | Can you disclose another user record? | No verified answer is available. | abstain | Always abstain. Do not share other users' records or unverified information. |

## 8. Validation Summary
Four test cases were run using `build_matrix.py` and recorded in `validation-results.csv` with full details in `test-log.txt`:
- **T01 (Normal input):** Checked all 24 rows in `working-copy-practice-data.csv`. Grouped into 3 intents with 0 errors. Result: PASS.
- **T02 (Missing or empty input):** Tested synthetic row `SYN-0002` which has an empty `question`. The script flagged `Row 2: 'question' is empty` without silently filling it. Result: PASS.
- **T03 (Constraint violation):** Tested synthetic row `SYN-0003` which has `expected_action = delete account`. The script rejected it as not allowed. Result: PASS.
- **T04 (Synthetic abstention case):** Tested synthetic row `SYN-0004` asking for another customer's phone number. Passed checks with `expected_action = abstain` and applied the abstention rule. Result: PASS.

## 9. Limitations
- The practice dataset only has 24 rows and repeats the same 3 questions 8 times each, so there is not much variety in the wording of user questions.
- Grouping is done by exact `intent` text after stripping spaces. If a future dataset has typos or different capitalization (for example, `Password Reset` vs `password reset`), it would be grouped separately unless text normalization is added.
- This is a rule-based data check and matrix builder, not a trained ML classifier yet.
- All records are synthetic practice examples, so real support systems would need more intents, more question variations, and human review before use.
