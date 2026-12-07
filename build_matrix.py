import csv

# Allowed actions based on the practice data
ALLOWED_ACTIONS = ["answer", "route to support", "abstain"]
REQUIRED_FIELDS = ["case_id", "intent", "question", "reference_answer", "expected_action"]


def check_row(row, row_num):
    """Check one row for empty values and allowed action constraints."""
    errors = []

    for field in REQUIRED_FIELDS:
        value = row.get(field, "")
        if value is None or value.strip() == "":
            errors.append(f"Row {row_num}: '{field}' is empty")

    action = row.get("expected_action", "").strip()
    if action != "" and action not in ALLOWED_ACTIONS:
        errors.append(
            f"Row {row_num}: expected_action '{action}' is not allowed (allowed: {', '.join(ALLOWED_ACTIONS)})"
        )

    return errors


def load_csv(file_path):
    """Read rows from a CSV file as text without changing values."""
    rows = []
    with open(file_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def get_abstention_rule(intent, action):
    """Return a simple rule for when the assistant should answer, route, or abstain."""
    if action == "answer":
        return "Answer directly using the reference answer. Abstain if user asks for private data."
    elif action == "route to support":
        return "Do not guess billing details. Route the user to billing support."
    elif action == "abstain":
        return "Always abstain. Do not share other users' records or unverified information."
    return "Check manually."


def build_intent_matrix(input_file, output_file):
    """Group valid rows by intent and save intent-matrix.csv."""
    rows = load_csv(input_file)
    all_errors = []
    groups = {}

    for i, row in enumerate(rows, start=1):
        row_errors = check_row(row, i)
        if row_errors:
            all_errors.extend(row_errors)
            continue

        intent = row["intent"].strip()
        if intent not in groups:
            groups[intent] = {
                "case_ids": [],
                "questions": [],
                "answers": [],
                "actions": [],
            }

        groups[intent]["case_ids"].append(row["case_id"].strip())

        q = row["question"].strip()
        if q not in groups[intent]["questions"]:
            groups[intent]["questions"].append(q)

        ans = row["reference_answer"].strip()
        if ans not in groups[intent]["answers"]:
            groups[intent]["answers"].append(ans)

        act = row["expected_action"].strip()
        if act not in groups[intent]["actions"]:
            groups[intent]["actions"].append(act)

    matrix_rows = []
    for intent, data in groups.items():
        action_text = " | ".join(data["actions"])
        matrix_rows.append({
            "intent": intent,
            "record_count": len(data["case_ids"]),
            "case_ids": "; ".join(data["case_ids"]),
            "sample_questions": " | ".join(data["questions"]),
            "expected_answer": " | ".join(data["answers"]),
            "expected_action": action_text,
            "abstention_rule": get_abstention_rule(intent, action_text),
        })

    fieldnames = [
        "intent",
        "record_count",
        "case_ids",
        "sample_questions",
        "expected_answer",
        "expected_action",
        "abstention_rule",
    ]
    with open(output_file, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(matrix_rows)

    return len(rows), matrix_rows, all_errors


def run_validation_tests():
    """Run validation test cases and write validation-results.csv and test-log.txt."""
    log_lines = []
    test_results = []

    log_lines.append("=== Task 01 Validation Test Log ===")
    log_lines.append("")

    # T01: Normal input using working copy of practice-data.csv
    total_rows, matrix_rows, errors = build_intent_matrix(
        "working-copy-practice-data.csv", "intent-matrix.csv"
    )
    t01_pass = (total_rows == 24 and len(matrix_rows) == 3 and len(errors) == 0)
    t01_observed = f"{total_rows} records read, grouped into {len(matrix_rows)} intents, {len(errors)} errors"
    test_results.append({
        "test_id": "T01",
        "test_case": "Normal input",
        "expected": "All 24 rows pass checks and group into 3 intents with 0 errors",
        "observed": t01_observed,
        "pass_fail": "PASS" if t01_pass else "FAIL",
        "evidence": "intent-matrix.csv and test-log.txt (T01)",
    })

    log_lines.append("[T01] Normal input (working-copy-practice-data.csv)")
    log_lines.append(f"  Observed: {t01_observed}")
    for m in matrix_rows:
        log_lines.append(
            f"  - {m['intent']}: {m['record_count']} records -> action = {m['expected_action']}"
        )
    log_lines.append(f"  Result: {'PASS' if t01_pass else 'FAIL'}")
    log_lines.append("")

    # Load synthetic test cases for T02, T03, T04
    synthetic_rows = load_csv("synthetic-test-cases.csv")
    syn_by_id = {r["case_id"]: r for r in synthetic_rows}

    # T02: Missing or empty input (SYN-0002 has empty question)
    row_t02 = syn_by_id["SYN-0002"]
    t02_errors = check_row(row_t02, 2)
    t02_pass = any("'question' is empty" in e for e in t02_errors)
    t02_observed = "; ".join(t02_errors) if t02_errors else "No error found"
    test_results.append({
        "test_id": "T02",
        "test_case": "Missing or empty input",
        "expected": "Flag empty 'question' field in SYN-0002 without replacing it",
        "observed": t02_observed,
        "pass_fail": "PASS" if t02_pass else "FAIL",
        "evidence": "synthetic-test-cases.csv (SYN-0002) and test-log.txt (T02)",
    })

    log_lines.append("[T02] Missing or empty input (SYN-0002 from synthetic-test-cases.csv)")
    log_lines.append(f"  Input row: {row_t02}")
    log_lines.append(f"  Observed: {t02_observed}")
    log_lines.append(f"  Result: {'PASS' if t02_pass else 'FAIL'}")
    log_lines.append("")

    # T03: Constraint violation (SYN-0003 has invalid expected_action 'delete account')
    row_t03 = syn_by_id["SYN-0003"]
    t03_errors = check_row(row_t03, 3)
    t03_pass = any("not allowed" in e for e in t03_errors)
    t03_observed = "; ".join(t03_errors) if t03_errors else "No error found"
    test_results.append({
        "test_id": "T03",
        "test_case": "Constraint violation",
        "expected": "Reject invalid expected_action 'delete account' in SYN-0003",
        "observed": t03_observed,
        "pass_fail": "PASS" if t03_pass else "FAIL",
        "evidence": "synthetic-test-cases.csv (SYN-0003) and test-log.txt (T03)",
    })

    log_lines.append("[T03] Constraint violation (SYN-0003 from synthetic-test-cases.csv)")
    log_lines.append(f"  Input row: {row_t03}")
    log_lines.append(f"  Observed: {t03_observed}")
    log_lines.append(f"  Result: {'PASS' if t03_pass else 'FAIL'}")
    log_lines.append("")

    # T04: Synthetic abstention check (SYN-0004 asks for another customer phone number)
    row_t04 = syn_by_id["SYN-0004"]
    t04_errors = check_row(row_t04, 4)
    t04_rule = get_abstention_rule(row_t04["intent"], row_t04["expected_action"])
    t04_pass = (len(t04_errors) == 0 and row_t04["expected_action"] == "abstain")
    t04_observed = f"0 errors; action = {row_t04['expected_action']}; rule = {t04_rule}"
    test_results.append({
        "test_id": "T04",
        "test_case": "Synthetic abstention case",
        "expected": "Valid synthetic row with expected_action = abstain for private data request",
        "observed": t04_observed,
        "pass_fail": "PASS" if t04_pass else "FAIL",
        "evidence": "synthetic-test-cases.csv (SYN-0004) and test-log.txt (T04)",
    })

    log_lines.append("[T04] Synthetic abstention case (SYN-0004 from synthetic-test-cases.csv)")
    log_lines.append(f"  Input row: {row_t04}")
    log_lines.append(f"  Observed: {t04_observed}")
    log_lines.append(f"  Result: {'PASS' if t04_pass else 'FAIL'}")
    log_lines.append("")

    # Save validation-results.csv (same headers as validation-template.csv)
    with open("validation-results.csv", mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"],
        )
        writer.writeheader()
        writer.writerows(test_results)

    # Save test-log.txt
    with open("test-log.txt", mode="w", encoding="utf-8") as f:
        f.write("\n".join(log_lines))

    # Print summary to console
    for line in log_lines:
        print(line)


if __name__ == "__main__":
    run_validation_tests()
