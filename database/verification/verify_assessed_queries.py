#!/usr/bin/env python3
"""Verify the eight assessed statements against complete independent D4 expectations."""

import argparse
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import runpy
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
QUERY_DIR = ROOT / "database/queries"
BUNDLE = QUERY_DIR / "assessed_queries.sql"
EVIDENCE = ROOT / "docs/evidence/database"
CONTROLS = Path(__file__).with_suffix(".sql")
D4 = runpy.run_path(str(Path(__file__).with_name("verify_seed_data.py")))
BUNDLE_HEADER = (
    "-- VoltLedger D5 | Eight assessed queries for an approved, seeded schema.\n"
    "-- Run in a dedicated connection with stop-on-error. Q01-Q03 share a rollback transaction.\n"
    "-- Supporting SELECTs show mutation evidence and do not add to the eight assessed queries.\n"
    "SET SESSION time_zone = '+00:00';"
)
CUTOFF = datetime(2026, 12, 6, 6, 30)
CUTOFF_DATE = CUTOFF.date().isoformat()
PERIODS = ("2026-10-01", "2026-11-01")
NOVEMBER = PERIODS[-1]
LEDGER = ("43319.96", "21387.54", "21932.42")
REF, NAME = "CV-D5-CRUD", "Ila Meravan"
OLD_PHONE, NEW_PHONE = "+1-202-555-0100", "+1-202-555-0101"
HEADERS = {
    "Q01": "inserted_rows consumer_id consumer_ref consumer_name contact_phone operational_state",
    "Q02-before": "consumer_ref original_contact_phone",
    "Q02": "updated_rows consumer_id consumer_ref consumer_name operational_state previous_contact_phone updated_contact_phone",
    "Q03-before": "consumer_ref operational_state account_count invitation_count meter_count direct_complaint_count",
    "Q03": "deleted_rows remaining_demo_rows",
    "Q04": "bill_ref consumer_ref consumer_name meter_serial billing_month opening_kwh closing_kwh consumption_kwh tariff_version billed_inr due_date",
    "Q05": "bill_ref consumer_name billing_month billed_inr paid_inr outstanding_inr payment_status due_date overdue",
    "Q06": "consumer_name meter_serial billing_month consumption_kwh cohort_average_kwh",
    "Q07": "consumer_ref consumer_name",
    "Q08": "consumer_ref consumer_name billed_meters total_consumption_kwh total_billed_inr",
}
EXPECTED_COUNTS = {"Q01": 1, "Q02": 1, "Q03": 1, "Q04": 36, "Q05": 20, "Q06": 7, "Q07": 8, "Q08": 5}


def require(actual, expected, context):
    if actual != expected:
        raise ValueError(f"{context}: expected {expected!r}, observed {actual!r}")


def bundle_text():
    files = sorted(QUERY_DIR.glob("Q0[1-8]_*.sql"))
    require([path.name[:3] for path in files], list(EXPECTED_COUNTS), "module list")
    return "\n\n".join([BUNDLE_HEADER, *(file.read_text().rstrip() for file in files)]) + "\n"


def assessed_mysql(mode, source):
    binary = shutil.which("mysql") or "/opt/homebrew/opt/mysql@8.4/bin/mysql"
    cmd = [binary, f"--login-path=voltledger-d2-{mode}", "--protocol=SOCKET", "--socket=/tmp/mysql.sock",
           f"--database={D4['TARGETS'][mode][0]}", "--default-character-set=utf8mb4",
           "--batch", "--raw", "--column-names", "--skip-reconnect", "--skip-force"]
    result = subprocess.run(cmd, input=source, capture_output=True, text=True)
    if result.returncode or result.stderr:
        raise RuntimeError(f"{mode} assessed execution failed: {result.stderr.strip()}")
    return result.stdout


def read_grids(raw):
    header_keys = {tuple(header.split()): name for name, header in HEADERS.items()}
    grids = {}
    current = None
    for line in raw.splitlines():
        fields = tuple(line.split("\t"))
        if fields in header_keys:
            current = header_keys[fields]
            require(current in grids, False, f"duplicate result grid {current}")
            grids[current] = []
        else:
            require(current is not None, True, "result row after a recognized header")
            require(len(fields), len(HEADERS[current].split()), f"{current} row width")
            grids[current].append(fields)
    require(list(grids), list(HEADERS), "output grids and sequence")
    return grids


def observe_controls(mode):
    raw = D4["mysql"](mode, CONTROLS.read_text())
    fields = {tag: values for tag, *values in (line.split("\t") for line in raw.splitlines())}
    schema, account = D4["TARGETS"][mode]
    require(fields["session"], [schema, account, "8.4.13", "1", "1", "1"], f"{mode} authenticated controls")
    require(fields["consumer_count_and_demo_ref"], ["18", "0"], f"{mode} consumer count and reserved reference")
    require(tuple(fields["ledger_inr"]), LEDGER, f"{mode} DECIMAL ledger totals")
    return int(fields["consumer_auto_increment"][0])


def approved_baseline():
    evidence = (EVIDENCE / "D4_DEVELOPMENT_PARITY.tsv").read_text().splitlines()
    tables = {}
    combined = None
    active = False
    for line in evidence:
        kind, *fields = line.split("\t")
        if kind == "SCHEMA":
            active = fields[0] == "dev"
        if active and kind == "TABLE":
            name, count, digest = fields
            tables[name] = (int(count), digest)
        if kind == "PARITY":
            require(fields[0], "MATCH", "D4 approved parity")
            combined = fields[1]
    require(len(tables), 13, "D4 table count")
    require(sum(count for count, _ in tables.values()), 532, "D4 row count")
    require(combined is not None, True, "D4 aggregate fingerprint")
    return tables, combined


def assert_snapshot(mode, snapshot, approved):
    _, counts, combined, hashes, _ = snapshot
    actual = {name: (count, hashes[name].hexdigest()) for name, count in counts.items()}
    require(actual, approved[0], f"{mode} all 13 table fingerprints")
    require(combined, approved[1], f"{mode} total fingerprint")


def estimate_reports(tables):
    # Compute from base rows and persistent identifiers, without evaluating the assessed SQL.
    indexed = D4["indexed"]
    consumers = indexed(tables["consumers"], "consumer_id")
    readings = indexed(tables["meter_readings"], "reading_id")
    tariffs = indexed(tables["tariff_versions"], "tariff_version_id")
    meters = indexed(tables["meters"], "meter_id")
    bills = indexed(tables["bills"], "bill_id")
    paid = defaultdict(Decimal)
    for payment in tables["payments"]:
        if datetime.fromisoformat(payment["posted_at"]) <= CUTOFF:
            paid[payment["bill_id"]] += Decimal(payment["posted_inr"])

    ledger = []
    outstanding = []
    november = []
    usage_by_owner = defaultdict(lambda: [set(), Decimal(0), Decimal(0)])
    for bill_id, bill in bills.items():
        month = bill["billing_month"]
        if month not in PERIODS:
            continue
        meter = meters[bill["meter_id"]]
        owner = consumers[meter["consumer_id"]]
        opening = Decimal(readings[bill["opening_reading_id"]]["cumulative_kwh"])
        closing = Decimal(readings[bill["closing_reading_id"]]["cumulative_kwh"])
        usage = closing - opening
        total = Decimal(bill["posted_total_inr"])
        reference, name, serial, due = bill["bill_ref"], owner["display_name"], meter["serial_number"], bill["due_date"]
        paid_amount = paid[bill_id]
        balance = total - paid_amount
        require(balance >= 0, True, f"{reference} no overpayment")
        ledger.append((reference, owner["consumer_ref"], name, serial, month, opening, closing,
                       usage, tariffs[bill["tariff_version_id"]]["version_ref"], total, due))
        if balance > 0:
            status = "UNPAID" if paid_amount == 0 else "PARTIALLY_PAID"
            overdue = "YES" if due < CUTOFF_DATE else "NO"
            outstanding.append((reference, name, month, total, paid_amount, balance, status, due, overdue))
        if month == NOVEMBER:
            november.append((name, serial, month, usage))
            owner_totals = usage_by_owner[owner["consumer_id"]]
            owner_totals[0].add(meter["meter_id"])
            owner_totals[1] += usage
            owner_totals[2] += total

    # Multiplication compares against the exact rational mean without division rounding.
    november_total = sum(row[-1] for row in november)
    november_count = len(november)
    mean = november_total / november_count
    require((november_count, mean), (18, Decimal("250.125")), "independent November cohort")
    above_average = [(*row, mean) for row in november if row[-1] * november_count > november_total]

    latest = {}
    for event in tables["complaint_events"]:
        if datetime.fromisoformat(event["event_at"]) <= CUTOFF:
            case_id = event["complaint_id"]
            if case_id not in latest or event["event_seq"] > latest[case_id]["event_seq"]:
                latest[case_id] = event
    unresolved = set()
    reopened = None
    for case in tables["complaints"]:
        case_id = case["complaint_id"]
        if case_id not in latest or latest[case_id]["new_status"] not in {"OPEN", "IN_PROGRESS"}:
            continue
        owner = case["general_consumer_id"]
        if case["context_meter_id"] is not None:
            owner = meters[case["context_meter_id"]]["consumer_id"]
        if case["context_bill_id"] is not None:
            owner = meters[bills[case["context_bill_id"]]["meter_id"]]["consumer_id"]
        unresolved.add((consumers[owner]["consumer_ref"], consumers[owner]["display_name"]))
        if case["complaint_ref"] == "CMP-D4-001":
            reopened = latest[case_id]["new_status"]
    require(reopened, "IN_PROGRESS", "owner-reopened fixture current status")

    high_use = [(consumers[owner]["consumer_ref"], consumers[owner]["display_name"], len(meter_ids), units, total)
                for owner, (meter_ids, units, total) in usage_by_owner.items() if units > 300]
    require(usage_by_owner[2][1], Decimal("300.000"), "strict threshold exclusion fixture")
    return {
        "Q04": sorted(ledger, key=lambda row: (row[4], row[1], row[3], row[0])),
        "Q05": sorted(outstanding, key=lambda row: (row[-1] == "NO", row[-2], -row[5], row[0])),
        "Q06": sorted(above_average, key=lambda row: (-row[3], row[1])),
        "Q07": sorted(unresolved),
        "Q08": sorted(high_use, key=lambda row: (-row[3], row[0])),
    }


def verify_grids(grids, reports, surrogate):
    require(grids["Q01"], [("1", str(surrogate), REF, NAME, OLD_PHONE, "ACTIVE")], "Q01 INSERT and default")
    require(grids["Q02-before"], [(REF, OLD_PHONE)], "Q02 original contact")
    require(grids["Q02"], [("1", str(surrogate), REF, NAME, "ACTIVE", OLD_PHONE, NEW_PHONE)], "Q02 UPDATE")
    require(grids["Q03-before"], [(REF, "ACTIVE", "0", "0", "0", "0")], "Q03 retention eligibility")
    require(grids["Q03"], [("1", "0")], "Q03 DELETE and zero remnant before rollback")
    for name, expected in reports.items():
        require(len(expected), EXPECTED_COUNTS[name], f"{name} independent expected row count")
        require(len(grids[name]), EXPECTED_COUNTS[name], f"{name} actual row count")
        actual = [tuple(type(value)(cell) for value, cell in zip(reference, row))
                  for row, reference in zip(grids[name], expected)]
        require(actual, expected, f"{name} exact values and order")

    q04, q05 = grids["Q04"], grids["Q05"]
    require(len({row[0] for row in q04}), 36, "unique Q04 bill grain")
    require(len({row[0] for row in q05}), 20, "unique Q05 bill grain")
    require(sum(Decimal(row[9]) for row in q04), Decimal(LEDGER[0]), "Q04 billed control total")
    require(sum(Decimal(row[5]) for row in q05), Decimal(LEDGER[2]), "Q05 outstanding control total")
    require(sum(row[-1] == "YES" for row in q05), 9, "overdue rows at fixed cutoff")
    require(sum(row[6] == "UNPAID" for row in q05), 8, "unpaid rows including zero-paid bills")


def execute_run(mode, run, approved, source, record):
    before = D4["collect"](mode)
    assert_snapshot(mode, before, approved)
    starting_id = observe_controls(mode)
    report = estimate_reports(before[0])
    raw = assessed_mysql(mode, source)
    # Take a fresh snapshot after this session's rollback.
    ending_id = observe_controls(mode)
    after = D4["collect"](mode)
    assert_snapshot(mode, after, approved)
    require(after[2], before[2], f"{mode} run {run} logical preservation")
    try:
        grids = read_grids(raw)
        verify_grids(grids, report, starting_id)
        require(ending_id, starting_id + 1, f"{mode} run {run} AUTO_INCREMENT advancement")
    except ValueError:
        if record:
            (EVIDENCE / f"D5_{mode.upper()}_RUN_{run}_FAILED.tsv").write_text(raw)
        raise
    if record:
        (EVIDENCE / f"D5_{mode.upper()}_RUN_{run}.tsv").write_text(raw)
    print(f"RUN\t{mode}\t{run}\t{before[4][0]}\t{before[4][1]}\t{before[4][2]}")
    print(f"FIXTURE\t{mode}\t{run}\t{sum(after[1].values())}\t{after[2]}\tall 13 matched")
    print(f"COUNTER\t{mode}\t{run}\t{starting_id}\t{ending_id}")
    print(f"CONTROL_LEDGER\t{mode}\t{run}\t" + "\t".join(LEDGER))
    for name, count in EXPECTED_COUNTS.items():
        observed = int(grids[name][0][0]) if name in {"Q01", "Q02", "Q03"} else len(grids[name])
        print(f"QUERY\t{mode}\t{run}\t{name}\t{count}\t{observed}\tPASS")
    return {name: rows for name, rows in grids.items() if name in report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assemble", action="store_true", help="rebuild only the portable SQL bundle")
    parser.add_argument("--record", action="store_true", help="write the raw result grids to the evidence directory")
    args = parser.parse_args()
    source = bundle_text()
    if args.assemble:
        BUNDLE.write_text(source)
        return
    require(BUNDLE.read_bytes(), source.encode("utf-8"), "canonical bundle matches all eight modules")
    print(f"SCRIPT_SHA256\t{sha256(BUNDLE.read_bytes()).hexdigest()}")
    approved = approved_baseline()
    verified = {}
    for mode in ("test", "dev"):
        for run in (1, 2):
            verified[mode, run] = execute_run(mode, run, approved, source, args.record)
    for observed in verified.values():
        require(observed, verified["test", 1], "byte-for-byte analytical parity and replay")
    print("RESULT_PARITY\tQ04-Q08\tMATCH\tboth databases, both runs")
    print("PASS\t32 assessed executions\tall verified")


if __name__ == "__main__":
    main()
