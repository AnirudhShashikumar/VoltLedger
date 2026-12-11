#!/usr/bin/env python3
"""Execute and independently verify the R5 portfolio against the frozen R4 fixture."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "seeds"))
from verify_demo_data import (AS_OF, AUDIT, BASE, CUTOFF, MONTH, RESERVED, current_schema, digest, results,
                              row_export, tsv)
from verify_r3 import Client, TARGETS, preflight, require


QUERY_DIR = BASE / "database/queries"
EVIDENCE = BASE / "docs/evidence"
MYSQL = "/opt/homebrew/opt/mysql@8.4/bin/mysql"
EXPECTED = {"Q04": 72, "Q05": 39, "Q06": 11, "Q07": 9, "Q08": 4}
NAME, OLD_PHONE, NEW_PHONE = "R5 Workshop Desk", "DEMO-R5-0100", "DEMO-R5-0101"
SESSION = """SET SESSION time_zone = '+00:00';
SET SESSION div_precision_increment = 4;
SELECT DATABASE() AS active_schema, CURRENT_USER() AS authenticated_account, VERSION() AS mysql_version,
       @@foreign_key_checks AS fk_checks, @@unique_checks AS unique_checks,
       IF(FIND_IN_SET('ONLY_FULL_GROUP_BY', @@sql_mode) > 0, 1, 0) AS full_group_by,
       IF(FIND_IN_SET('STRICT_TRANS_TABLES', @@sql_mode) > 0
          OR FIND_IN_SET('STRICT_ALL_TABLES', @@sql_mode) > 0, 1, 0) AS strict_mode,
       @@session.time_zone AS session_zone, @@session.div_precision_increment AS division_increment;
"""
HEADERS = {
    "session": "active_schema authenticated_account mysql_version fk_checks unique_checks full_group_by strict_mode session_zone division_increment",
    "Q01-before": "existing_demo_consumers",
    "Q01": "inserted_rows consumer_id consumer_ref consumer_name contact_phone status",
    "Q02-before": "consumer_ref original_contact_phone",
    "Q02": "updated_rows consumer_id consumer_ref updated_contact_phone",
    "Q03-before": "consumer_ref dependent_meters direct_complaints bill_linked_complaints",
    "Q03": "deleted_rows remaining_after_delete",
    "Q03-rollback": "remaining_after_rollback",
    "Q04": "bill_id consumer_ref consumer_name meter_number billing_month opening_kwh closing_kwh consumption_kwh billed_inr due_date",
    "Q05": "bill_id consumer_ref consumer_name meter_number billing_month due_date billed_inr paid_inr outstanding_inr payment_status overdue",
    "Q06": "bill_id consumer_ref consumer_name meter_number billing_month consumption_kwh november_average_kwh",
    "Q07": "consumer_ref consumer_name",
    "Q08": "consumer_ref consumer_name billed_meters total_consumption_kwh",
}


def read_tsv(name):
    with (EVIDENCE / name).open() as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def load_approved_baseline():
    fingerprints = read_tsv("R4_FIXTURE_FINGERPRINTS.tsv")
    current = [row for row in fingerprints if row["snapshot"] == "dev"]
    require(len(current) == 8 and current[-1]["relation"] == "ALL", "R4 fingerprint inventory")
    approved_tables = [(r["relation"], int(r["rows"]), r["sha256"]) for r in current[:-1]]
    approved_total = current[-1]["sha256"]
    require(sum(row[1] for row in approved_tables) == int(current[-1]["rows"]) == 300, "R4 row count")
    finances = {row["metric"]: Decimal(row["independent_value"])
                for row in read_tsv("R4_FINANCIAL_RECONCILIATION.tsv") if row["snapshot"] == "dev"}
    forecast = json.loads((EVIDENCE / "R4_EXPECTED_QUERY_COUNTS.json").read_text())
    return approved_tables, approved_total, finances, forecast


def split_bundle():
    files = sorted(QUERY_DIR.glob("Q0[1-8]_*.sql"))
    require([p.name[:3] for p in files] == [f"Q{i:02d}" for i in range(1, 9)], "R5 module inventory")
    modules = [p.read_text() for p in files]
    source = (QUERY_DIR / "assessed_queries.sql").read_text()
    require("\n".join(modules) == source, "The consolidated bundle must match the eight modules byte-for-byte")
    crud = "\n".join(modules[:3]) + "\n"
    reports = "\n".join(modules[3:])
    require(crud + reports == source, "Bundle split must preserve exact SQL")
    return crud, reports, sha256(source.encode()).hexdigest()


def snapshot(client, schema, phase, approved):
    columns = defaultdict(list)
    for line in schema.splitlines():
        if line.startswith("COLUMN\t"):
            _, table, _, column, *_ = line.split("\t")
            columns[table].append(column)
    read = ("SET SESSION time_zone = '+00:00';\n"
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\n"
            "START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;\n"
            + AUDIT.read_text() + "\n" + row_export(columns) + "\nROLLBACK;")
    audited, finances, query_forecast = results(phase, client.query(read), columns)
    fingerprints = audited.fingerprints()
    combined = digest("".join(f"{name}\t{count}\t{hash_}\n" for name, count, hash_ in fingerprints))
    require((fingerprints, combined, finances) == approved[:3], f"{phase}: canonical R4 snapshot drift")
    require(query_forecast["R6"] == approved[3]["R6"], f"{phase}: R6 payment range changed")
    return audited.tables, fingerprints, combined


def independent_grids(tables, approved):
    """Build expected rows from base records using Python joins, sums and set membership."""
    consumers = {row["consumer_id"]: (row["consumer_ref"], row["full_name"]) for row in tables["consumer"]}
    meters = {row["meter_id"]: (row["consumer_id"], row["meter_number"]) for row in tables["meter"]}
    readings = {(row["meter_id"], row["reading_month"]): Decimal(row["cumulative_kwh"])
                for row in tables["meter_reading"]}
    paid = defaultdict(lambda: Decimal("0.00"))
    for p in tables["payment"]:
        if datetime.fromisoformat(p["posted_at"]) < CUTOFF:
            paid[p["bill_id"]] += Decimal(p["amount_inr"])

    billing = []
    outstanding = []
    november = []
    by_owner = defaultdict(dict)
    bill_owners = {}
    for b in tables["bill"]:
        bill_id, meter, month = b["bill_id"], b["meter_id"], b["opening_month"]
        owner, number = meters[meter]
        ref, name = consumers[owner]
        bill_owners[bill_id] = owner
        opening = readings[meter, month]
        closing = readings[meter, b["closing_month"]]
        used = closing - opening
        amount = Decimal(b["posted_amount_inr"])
        due = b["due_on"]
        if month in ("2026-09-01", "2026-10-01", "2026-11-01"):
            billing.append((bill_id, ref, name, number, month, opening, closing, used, amount, due))
        balance = amount - paid[bill_id]
        if b["issued_on"] <= AS_OF.isoformat() and balance > 0:
            outstanding.append((bill_id, ref, name, number, month, due, amount, paid[bill_id], balance,
                                "UNPAID" if paid[bill_id] == 0 else "PARTIALLY_PAID",
                                "YES" if due < AS_OF.isoformat() else "NO"))
        if month == MONTH:
            november.append((bill_id, ref, name, number, month, used))
            require(meter not in by_owner[owner], "Duplicate monthly bill would inflate Q08")
            by_owner[owner][meter] = used

    cohort_total = sum(row[-1] for row in november)
    mean = cohort_total / len(november)
    display_mean = mean.quantize(Decimal("0.0000001"), rounding=ROUND_HALF_UP)
    # Compare to the exact rational population mean without rounding.
    above_average = [(*row, display_mean) for row in november if row[-1] * len(november) > cohort_total]
    general = set()
    linked = set()
    for q in tables["complaint"]:
        if q["status"] in ("OPEN", "IN_PROGRESS"):
            if q["general_consumer_id"] is None:
                linked.add(bill_owners[q["bill_id"]])
            else:
                general.add(q["general_consumer_id"])
    qualifying = {owner: sum(values.values()) for owner, values in by_owner.items() if sum(values.values()) > 500}
    combined_only = {str(owner): [str(used) for _, used in sorted(by_owner[owner].items())]
                     for owner in qualifying if max(by_owner[owner].values()) <= 500}

    require(sorted(r[0] for r in outstanding) == approved["Q05"]["ids"], "R4 expected Q05 bill membership")
    require(sorted(r[0] for r in above_average) == approved["Q06"]["ids"], "R4 expected Q06 bill membership")
    require((str(cohort_total), len(november)) == (approved["Q06"]["sum_kwh"], approved["Q06"]["cohort_bills"]),
            "R4 November average population")
    require(sorted(general) == approved["Q07"]["general"] and sorted(linked) == approved["Q07"]["bill"],
            "R4 complaint ownership branches")
    require(combined_only == approved["Q08"]["qualify_only_combined"]
            and {str(k): str(v) for k, v in qualifying.items()} == approved["Q08"]["totals_kwh"],
            "R4 multi-meter threshold totals")

    analytical = {
        "Q04": sorted(billing, key=lambda row: (row[4], row[1], row[3], row[0])),
        "Q05": sorted(outstanding, key=lambda row: (row[5], row[0])),
        "Q06": sorted(above_average, key=lambda row: (-row[5], row[0])),
        "Q07": sorted(consumers[owner] for owner in general | linked),
        "Q08": sorted(((*consumers[owner], len(by_owner[owner]), units) for owner, units in qualifying.items()),
                      key=lambda row: (-row[3], row[0])),
    }
    return analytical, (cohort_total, len(november), len(general), len(linked), len(general & linked), combined_only)


def read_grids(raw, order):
    headers = {tuple(HEADERS[name].split()): name for name in order}
    grids = {}
    current = None
    for line in raw.splitlines():
        fields = tuple(line.split("\t"))
        if fields in headers:
            current = headers[fields]
            require(current not in grids, f"Duplicate result grid: {current}")
            grids[current] = []
        else:
            require(current is not None and len(fields) == len(HEADERS[current].split()), "Unexpected grid row")
            grids[current].append(fields)
    require(list(grids) == list(order), f"Unexpected grid sequence {list(grids)}")
    return grids


def run_part(client, sql, order):
    completed = subprocess.run([*client.command, "--column-names"], input=SESSION + sql, text=True,
                               capture_output=True, timeout=25)
    require(completed.returncode == 0 and not completed.stderr,
            f"{client.schema}/{client.account}: assessed execution failed: {completed.stderr.strip()}")
    grids = read_grids(completed.stdout, ("session", *order))
    require(grids.pop("session") == [(client.schema, client.account + "@localhost", "8.4.13",
                                       "1", "1", "1", "1", "+00:00", "4")],
            f"{client.schema}: assessed SQL session settings")
    return grids, completed.stdout


def next_id(owner):
    return int(owner.query("SET SESSION information_schema_stats_expiry = 0;"
                           "SELECT AUTO_INCREMENT FROM information_schema.TABLES "
                           "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'consumer';"))


def crud_oracle(actual, reserved_id):
    require(len(actual["Q01"]) == 1, "Q01 must return one inserted consumer")
    allocated = int(actual["Q01"][0][1])
    require(allocated >= reserved_id, "Q01 allocated ID falls below the pre-run engine counter")
    return {
        "Q01-before": [(0,)],
        "Q01": [(1, allocated, RESERVED, NAME, OLD_PHONE, "ACTIVE")],
        "Q02-before": [(RESERVED, OLD_PHONE)],
        "Q02": [(1, allocated, RESERVED, NEW_PHONE)],
        "Q03-before": [(RESERVED, 0, 0, 0)],
        "Q03": [(1, 0)],
        "Q03-rollback": [(0,)],
    }, allocated


def compare(run, actual, expected):
    require(list(actual) == list(expected), f"{run}: unexpected result grid sequence")
    for name, rows in expected.items():
        if name in EXPECTED:
            require(len(rows) == EXPECTED[name], f"{name}: independent count differs from approved R4 scenario")
        require(len(actual[name]) == len(rows), f"{run}/{name}: expected {len(rows)} rows, got {len(actual[name])}")
        for number, (actual_row, expected_row) in enumerate(zip(actual[name], rows), 1):
            require(actual_row == tuple(map(str, expected_row)),
                    f"{run}/{name} row {number}: expected {expected_row!r}, got {actual_row!r}")
            yield (run, name, number, "PASS", json.dumps(expected_row, default=str, ensure_ascii=False),
                   json.dumps(actual_row, ensure_ascii=False))


def semantic_controls(actual, finances):
    billing = actual["Q04"]
    outstanding = actual["Q05"]
    require(sum(Decimal(row[7]) for row in billing) == finances["consumption_kwh"], "Q04 consumption total")
    require(sum(Decimal(row[8]) for row in billing) == finances["billed_inr"], "Q04 billed total")
    balances = tuple(sum(Decimal(row[col]) for row in outstanding) for col in (6, 7, 8))
    require(balances[0] == balances[1] + balances[2] and balances[2] == finances["outstanding_inr"],
            "Q05 outstanding total does not reconcile to the full R4 ledger")
    states = Counter(row[9] for row in outstanding)
    overdue = sum(row[10] == "YES" for row in outstanding)
    require(states == {"UNPAID": 18, "PARTIALLY_PAID": 21} and overdue == 30, "Q05 category reconciliation")
    require(len({row[0] for row in billing}) == 72 and len({row[0] for row in outstanding}) == 39,
            "Q04/Q05 bill-grain fan-out")
    return balances


def run(output):
    approved = load_approved_baseline()
    crud, reports, bundle_hash = split_bundle()
    output.mkdir(parents=True, exist_ok=True)
    checks, comparisons, preservation = [], [], []
    cross_run = None
    for mode, (schema, owner, runtime) in TARGETS.items():
        base = [MYSQL, "--no-defaults"]
        owned = Client([*base, f"--login-path=voltledger-v2-{mode}", "--socket=/tmp/mysql.sock"], schema, owner)
        readonly = Client([*base, f"--login-path=voltledger-v2-{mode}-run", "--socket=/tmp/mysql.sock"], schema, runtime)
        for role, client in (("owner", owned), ("runtime", readonly)):
            detail = preflight(client, role == "runtime", allow_test_index=mode == "test" and role == "owner")
            checks.append((mode, "preflight", role, "PASS", " | ".join(detail)))
        reference = current_schema(owned, mode)
        for attempt in (1, 2):
            label = f"{mode.upper()}_RUN_{attempt}"
            schema_before = current_schema(owned, mode)
            require(schema_before == reference, f"{label}: R3 metadata drift before execution")
            tables, before_rows, before_hash = snapshot(readonly, schema_before, f"{label} before", approved)
            expected, context = independent_grids(tables, approved[3])
            cohort_total, cohort_size, direct, bill_linked, both, combined_only = context
            auto_before = next_id(owned)

            actual_crud, crud_raw = run_part(owned, crud, tuple(HEADERS)[1:8])
            actual_reports, reports_raw = run_part(
                readonly, "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\n"
                          "START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;\n"
                          + reports + "ROLLBACK;\n",
                tuple(EXPECTED),
            )
            (output / f"R5_{label}.tsv").write_text(crud_raw + reports_raw)
            expected_crud, allocated = crud_oracle(actual_crud, auto_before)
            actual = {**actual_crud, **actual_reports}
            comparisons.extend(compare(label, actual, {**expected_crud, **expected}))
            balances = semantic_controls(actual, approved[2])
            if cross_run is not None:
                require(actual_reports == cross_run, f"{label}: analytical result drift across executions")
            cross_run = actual_reports

            auto_after = next_id(owned)
            require(auto_after > allocated >= auto_before, f"{label}: unexpected AUTO_INCREMENT evidence")
            schema_after = current_schema(owned, mode)
            require(schema_after == schema_before, f"{label}: physical metadata changed")
            _, after_rows, after_hash = snapshot(readonly, schema_after, f"{label} after", approved)
            require((before_rows, before_hash) == (after_rows, after_hash), f"{label}: canonical fixture changed")
            for stage, rows, whole in (("before", before_rows, before_hash), ("after", after_rows, after_hash)):
                preservation.extend((label, stage, *row) for row in rows)
                preservation.append((label, stage, "ALL", 300, whole))

            for query, count in {"Q01": 1, "Q02": 1, "Q03": 1, **EXPECTED}.items():
                meaning = "affected row" if query in ("Q01", "Q02", "Q03") else "result rows"
                checks.append((mode, attempt, query, "PASS", f"{count} {meaning}, complete results matched"))
            checks.extend((
                (mode, attempt, "ledger", "PASS", "R4 financial metrics unchanged before and after"),
                (mode, attempt, "Q05_outstanding_subset", "PASS", "billed / paid / outstanding INR = "
                 + " / ".join(map(str, balances))),
                (mode, attempt, "Q06_population", "PASS",
                 f"{cohort_size} bills / {cohort_total} kWh / MySQL average {actual['Q06'][0][6]} kWh"),
                (mode, attempt, "Q07_ownership", "PASS",
                 f"{direct} direct / {bill_linked} bill-linked / {both} in both / 9 distinct"),
                (mode, attempt, "Q08_combined_only", "PASS", json.dumps(combined_only)),
                (mode, attempt, "reserved_consumer", "PASS", "absent before INSERT, after DELETE and after ROLLBACK"),
                (mode, attempt, "auto_increment", "PASS", f"next before={auto_before}; demo ID={allocated}; next after={auto_after}"),
                (mode, attempt, "schema", "PASS", digest(schema_after)),
                (mode, attempt, "fixture", "PASS", after_hash),
                (mode, attempt, "R6_candidate", "PASS", "VL-R4-R021 is the single receipt in the 54-payment fixture"),
            ))
    checks.append(("all", "four runs", "assessed_bundle_sha256", "PASS", bundle_hash))
    tsv(output / "R5_EXECUTION_CHECKS.tsv", ("target", "run", "check", "result", "detail"), checks)
    tsv(output / "R5_INDEPENDENT_QUERY_COMPARISON.tsv",
        ("run", "grid", "row", "result", "expected_cells", "mysql_cells"), comparisons)
    tsv(output / "R5_FIXTURE_PRESERVATION.tsv", ("run", "stage", "relation", "rows", "sha256"), preservation)
    print(f"R5: 32 assessed executions; {len(comparisons)} checked output rows; identical analytical grids and R4 baselines.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory for actual R5 execution evidence")
    run(parser.parse_args().output)


if __name__ == "__main__":
    main()
