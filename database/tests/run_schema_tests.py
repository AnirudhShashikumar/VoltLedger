#!/usr/bin/env python3
"""Run the isolated SQL constraint cases and require each exact MySQL outcome."""

from bisect import bisect_right
from collections import Counter
from pathlib import Path
import re
import shutil
import subprocess


SQL = Path(__file__).with_name("schema_constraint_tests.sql")
TABLES = (
    "consumers", "user_accounts", "enrollment_invitations", "meters", "meter_readings",
    "tariff_versions", "tariff_slabs", "bills", "bill_items", "payments", "complaints",
    "complaint_events", "audit_events",
)


def mysql_command():
    mysql = shutil.which("mysql") or "/opt/homebrew/opt/mysql@8.4/bin/mysql"
    return [mysql, "--login-path=voltledger-d2-test", "--protocol=SOCKET", "--socket=/tmp/mysql.sock",
            "--database=voltledger_test", "--batch", "--raw", "--skip-column-names", "--skip-reconnect"]


def exact_counts(command):
    query = " UNION ALL ".join(f"SELECT '{name}', COUNT(*) FROM voltledger_test.{name}" for name in TABLES)
    result = subprocess.run([*command, "--execute", query], capture_output=True, text=True, check=True)
    return {name: int(count) for name, count in (line.split("\t") for line in result.stdout.splitlines())}


def run():
    cmd = mysql_command()
    preflight = subprocess.run([*cmd, "--execute",
        "SELECT CURRENT_USER(), DATABASE(), @@foreign_key_checks, "
        "FIND_IN_SET('STRICT_TRANS_TABLES', @@session.sql_mode) > 0 "
        "OR FIND_IN_SET('STRICT_ALL_TABLES', @@session.sql_mode) > 0"],
        capture_output=True, text=True, check=True).stdout.strip()
    if preflight != "voltledger_test@localhost\tvoltledger_test\t1\t1":
        raise SystemExit(f"Unexpected test session: {preflight!r}")
    if exact_counts(cmd) != dict.fromkeys(TABLES, 0):
        raise SystemExit("All test tables must be empty before running the rollback fixture.")

    source = SQL.read_text()
    cases = {}
    starts = []
    for number, line in enumerate(source.splitlines(), 1):
        if line.startswith("-- expect "):
            case, code, *details = (part.strip() for part in line[10:].split("|"))
            needle, description = details if int(code) else ("", details[0])
            cases[case] = (int(code), needle, description)
            starts.append(number)
    if len(cases) != len(starts) or not cases:
        raise SystemExit("Duplicate or missing test identifiers.")

    result = subprocess.run([*cmd, "--force"], input=source, capture_output=True, text=True)
    errors = {}
    unexpected = []
    for line in result.stderr.splitlines():
        match = re.fullmatch(r"ERROR (\d+) \(([0-9A-Z]+)\) at line (\d+): (.*)", line)
        if not match:
            unexpected.append(line)
            continue
        code, state, number, message = match.groups()
        index = bisect_right(starts, int(number)) - 1
        case = list(cases)[index] if index >= 0 else None
        if case is None or case in errors or not cases[case][0]:
            unexpected.append(line)
        else:
            errors[case] = (int(code), state, message)

    positives = Counter(result.stdout.splitlines())
    if result.returncode:
        unexpected.append(f"MySQL client exit {result.returncode}")
    for line in positives:
        if not re.fullmatch(r"D2:P\d+:PASS", line):
            unexpected.append(line)
    failures = 0
    print("Case\tResult\tExpected errno\tObserved errno\tSQLSTATE\tConstraint or field\tScenario")
    for case, (expected, needle, description) in cases.items():
        code, state, message = errors.get(case, (0, "00000", ""))
        passed = (code == expected and needle in message) if expected else positives[f"D2:{case}:PASS"] == 1
        failures += not passed
        print(f"{case}\t{'PASS' if passed else 'FAIL'}\t{expected}\t{code}\t{state}\t{needle or '-'}\t{description}")
        if not passed and message:
            unexpected.append(f"{case}: {message}")

    remaining = exact_counts(cmd)
    if remaining != dict.fromkeys(TABLES, 0):
        unexpected.append(f"Rows remaining after rollback: {remaining}")
    print(f"Summary\t{len(cases) - failures} passed\t{failures} failed\t{len(unexpected)} unexpected errors")
    print("Post-rollback exact row counts\t" + "\t".join(f"{name}={rows}" for name, rows in remaining.items()))
    if failures or unexpected:
        for issue in unexpected:
            print(issue)
        raise SystemExit(1)


if __name__ == "__main__":
    run()
