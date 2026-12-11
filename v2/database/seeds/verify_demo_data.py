#!/usr/bin/env python3
"""Verify R4 fixtures, or rehearse and install the canonical SQL in test then development."""

import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tests"))
from verify_r3 import BASE, Client, TARGETS, empty, metadata, preflight, require, verify_metadata


SQL = HERE / "001_demo_data.sql"
AUDIT = HERE.parent / "verification/audit_demo_data.sql"
R3 = BASE / "docs/evidence"
COUNTS = {"consumer": 18, "meter": 24, "meter_reading": 96, "tariff": 16, "bill": 72, "payment": 54, "complaint": 20}
AS_OF = date(2026, 12, 9)
MONTH = "2026-11-01"
RESERVED = "VL-R5-CRUD-001"
LATER = "2027-01-01"
IST = timedelta(hours=5, minutes=30)
CUTOFF = datetime(2026, 12, 9, 18, 30)
RANGE_START = datetime(2026, 11, 18, 18, 30)
RANGE_END = datetime(2026, 11, 19, 18, 30)
PAISE = Decimal("0.01")
ZERO = Decimal("0.00")
ACADEMIC = {
    Decimal(kwh): Decimal(inr) for kwh, inr in (
        ("0", "0.00"), ("50", "150.00"), ("100", "300.00"), ("150", "525.00"),
        ("200", "750.00"), ("250", "1050.00"), ("300", "1350.00"),
        ("350", "1725.00"), ("400", "2100.00"), ("0.005", "0.02"), ("100.010", "300.05"),
    )
}


def tsv(file, header, rows):
    lines = [header, *rows]
    file.write_text("".join("\t".join(map(str, row)) + "\n" for row in lines))


def digest(value):
    return sha256(value.encode()).hexdigest()


class Audit:
    def __init__(self, phase, columns):
        self.phase = phase
        self.columns = columns
        self.checks = []
        self.tables = defaultdict(list)
        self.hashers = {name: sha256() for name in COUNTS}
        self.sql_slabs = defaultdict(list)
        self.counts = {}
        self.sql_metrics = {}
        self.bill_checks = []
        self.slab_checks = []

    def check(self, source, rule, violations, detail=""):
        self.checks.append((self.phase, source, rule, int(violations), detail))

    def collect(self, output):
        for line in output.splitlines():
            tag, *parts = line.split("\t")
            if tag == "ROW":
                table, payload = parts
                self.hashers[table].update((payload + "\n").encode())
                values = json.loads(payload, parse_float=Decimal)
                self.tables[table].append(dict(zip(self.columns[table], values)))
            elif tag == "ASSERT":
                rule, violations = parts
                count = Decimal(violations)
                require(count >= 0 and count == int(count), f"Non-integral SQL violation count: {rule}")
                self.check("MySQL", rule, int(count))
            elif tag == "COUNT":
                table, count = parts
                self.counts[table] = int(count)
            elif tag == "METRIC":
                key, value = parts
                self.sql_metrics[key] = Decimal(value)
            elif tag == "SLAB":
                bill_id, applied, *values = parts
                self.sql_slabs[int(bill_id)].append((applied, *(Decimal(v) if v != "NULL" else None for v in values)))
            else:
                raise ValueError(f"Unexpected audit record: {tag}")
        for table, count in COUNTS.items():
            self.check("MySQL + Python", f"count_{table}",
                       (self.counts.get(table) != count or len(self.tables[table]) != count),
                       f"expected={count}; queried={self.counts.get(table)}; exported={len(self.tables[table])}")

    def fingerprints(self):
        return [(name, len(self.tables[name]), hasher.hexdigest()) for name, hasher in self.hashers.items()]

    def analyze(self):
        meters = {m["meter_id"]: m for m in self.tables["meter"]}
        readings = {(r["meter_id"], r["reading_month"]): Decimal(r["cumulative_kwh"])
                    for r in self.tables["meter_reading"]}
        plans = defaultdict(list)
        for rate in self.tables["tariff"]:
            plans[rate["effective_month"]].append((Decimal(rate["lower_kwh"]), Decimal(rate["rate_inr_per_kwh"])))
        for rows in plans.values():
            rows.sort()
        expected_months = {"2026-09-01", "2026-10-01", "2026-11-01", LATER}
        self.check("Python", "expected_tariff_months_and_baseline_rates",
                   set(plans) != expected_months or plans["2026-09-01"] != [
                       (Decimal(lower), Decimal(rate)) for lower, rate in
                       (("0", "3.00"), ("100", "4.50"), ("200", "6.00"), ("300", "7.50"))
                   ])
        verified = {}
        baseline = {}
        for bill in self.tables["bill"]:
            bid, period, meter = bill["bill_id"], bill["opening_month"], bill["meter_id"]
            actual = Decimal(bill["posted_amount_inr"])
            opening = readings[(meter, period)]
            closing = readings[(meter, bill["closing_month"])]
            consumption = closing - opening
            applied = max(effective for effective in plans if effective <= period)
            remaining = consumption
            expected = ZERO
            model_slabs = []
            for index, (lower, rate) in enumerate(plans[applied]):
                upper = plans[applied][index + 1][0] if index + 1 < len(plans[applied]) else None
                allocated = remaining if upper is None else min(remaining, upper - lower)
                remaining -= allocated
                charge = (allocated * rate).quantize(PAISE, rounding=ROUND_HALF_UP)
                expected += charge
                model_slabs.append((applied, opening, closing, consumption, lower, upper, rate, allocated, charge, actual))
            sql = self.sql_slabs.get(bid, [])
            ok = remaining == 0 and consumption >= 0 and expected == actual and sql == model_slabs
            self.check("Python Decimal vs MySQL", f"bill_{bid}_inputs_bands_and_posted_total", not ok)
            self.bill_checks.append((self.phase, bid, meter, period, bill["closing_month"], f"{opening:.3f}",
                                     f"{closing:.3f}", f"{consumption:.3f}", applied, f"{expected:.2f}",
                                     f"{actual:.2f}", f"{actual - expected:.2f}", "PASS" if ok else "FAIL"))
            for position, row in enumerate(model_slabs):
                _, _, _, _, lower, upper, rate, allocated, charge, _ = row
                observed = sql[position] if position < len(sql) else None
                self.slab_checks.append((self.phase, bid, position + 1, applied, f"{lower:.3f}",
                                         "open" if upper is None else f"{upper:.3f}", f"{rate:.4f}", f"{allocated:.3f}",
                                         "missing" if observed is None else f"{observed[-3]:.3f}", f"{charge:.2f}",
                                         "missing" if observed is None else f"{observed[-2]:.2f}",
                                         "PASS" if observed == row else "FAIL"))
            if period == "2026-09-01":
                baseline[consumption] = expected
            verified[bid] = bill, consumption, expected
        self.check("Python", "academic_examples_and_half_paise",
                   any(baseline.get(kwh) != amount for kwh, amount in ACADEMIC.items()),
                   f"{len(ACADEMIC)} pinned academic examples")
        self.check("Python", "all_slab_rows_are_accounted_for",
                   set(self.sql_slabs) != set(verified) or sum(map(len, self.sql_slabs.values())) != 288)

        paid = defaultdict(lambda: ZERO)
        receipts = Counter()
        time_classes = Counter()
        selected_receipts = []
        for payment in self.tables["payment"]:
            bill = verified[payment["bill_id"]][0]
            posted = datetime.fromisoformat(payment["posted_at"])
            local_date = (posted + IST).date()
            if RANGE_START <= posted < RANGE_END:
                selected_receipts.append(payment["receipt_ref"])
            if posted < CUTOFF:
                paid[bill["bill_id"]] += Decimal(payment["amount_inr"])
                receipts[bill["bill_id"]] += 1
                time_classes["on_time" if local_date <= date.fromisoformat(bill["due_on"]) else "late"] += 1
        counts = Counter()
        overdues = []
        outstanding_ids = []
        for bid, (bill, _, amount) in verified.items():
            balance = amount - paid[bid]
            if amount == 0:
                counts["zero_value_bills"] += 1
            elif balance == 0:
                counts["paid_positive_bills"] += 1
            elif paid[bid] > 0:
                counts["partial_bills"] += 1
            else:
                counts["unpaid_positive_bills"] += 1
            if balance > 0:
                outstanding_ids.append(bid)
                if date.fromisoformat(bill["due_on"]) < AS_OF:
                    overdues.append(bid)
        billed = sum(expected for _, _, expected in verified.values())
        collected = sum(paid.values(), ZERO)
        outstanding = sum((expected - paid[bid] for bid, (_, _, expected) in verified.items()), ZERO)
        metrics = {
            "consumption_kwh": sum(consumption for _, consumption, _ in verified.values()),
            "billed_inr": billed, "paid_inr": collected, "outstanding_inr": outstanding,
            "collection_efficiency_pct": (collected * 100 / billed).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP),
            **{key: counts[key] for key in ("paid_positive_bills", "partial_bills", "unpaid_positive_bills", "zero_value_bills")},
            "overdue_outstanding_bills": len(overdues),
            "multiple_payment_bills": sum(count > 1 for count in receipts.values()),
            "on_time_payments": time_classes["on_time"], "late_payments": time_classes["late"],
        }
        self.check("Python", "disjoint_bill_categories_and_full_collection_reconciliation",
                   sum(counts.values()) != len(verified) or billed != collected + outstanding
                   or any(paid[bid] > amount for bid, (_, _, amount) in verified.items()))
        self.check("Python", "meaningful_payment_cases",
                   not all(metrics[k] > 0 for k in metrics) or sum(time_classes.values()) != len(self.tables["payment"]))
        self.check("Python vs MySQL", "financial_rollup_all_metrics", self.sql_metrics != metrics)

        consumer_ids = {row["consumer_id"] for row in self.tables["consumer"]}
        owners = Counter(m["consumer_id"] for m in meters.values())
        self.check("Python", "meter_ownership_scenarios", distribution(owners, consumer_ids) != (1, 10, 7))
        self.check("Python", "no_leftover_test_identifiers",
                   any(row["consumer_ref"] == RESERVED for row in self.tables["consumer"])
                   or any(r["consumer_id"] > 18 for r in self.tables["consumer"])
                   or any(not m["meter_number"].startswith("VL-R4-M") for m in meters.values())
                   or any(not row["receipt_ref"].startswith("VL-R4-R") for row in self.tables["payment"]))
        complaint_states = Counter()
        owner_complaints = Counter()
        unresolved = {"general": set(), "bill": set()}
        ownership_paths = Counter()
        invalid_owners = 0
        for complaint in self.tables["complaint"]:
            bill_linked = complaint["bill_id"] is not None
            if bill_linked:
                bill = verified[complaint["bill_id"]][0]
                owner = meters[bill["meter_id"]]["consumer_id"]
                invalid_owners += int(complaint["general_consumer_id"] is not None or owner not in consumer_ids)
                path = "bill"
            else:
                owner = complaint["general_consumer_id"]
                invalid_owners += int(owner not in consumer_ids)
                path = "general"
            ownership_paths[path] += 1
            owner_complaints[owner] += 1
            complaint_states[complaint["status"]] += 1
            if complaint["status"] in ("OPEN", "IN_PROGRESS"):
                unresolved[path].add(owner)
        self.check("Python", "complaint_ownership_and_status_coverage",
                   invalid_owners + int(set(complaint_states) != {"OPEN", "IN_PROGRESS", "RESOLVED"}
                                        or ownership_paths != {"general": 10, "bill": 10}
                                        or max(owner_complaints.values()) < 2 or not consumer_ids - owner_complaints.keys()))

        monthly = [(bid, bill["meter_id"], consumption) for bid, (bill, consumption, _) in verified.items()
                   if bill["opening_month"] == MONTH]
        month_total = sum(used for _, _, used in monthly)
        monthly_count = len(monthly)
        above_average = [bid for bid, _, used in monthly if used * monthly_count > month_total]
        summed_usage = defaultdict(list)
        for _, meter, used in monthly:
            summed_usage[meters[meter]["consumer_id"]].append(used)
        above_threshold = {owner: sum(values) for owner, values in summed_usage.items() if sum(values) > 500}
        combined_only = [owner for owner in above_threshold if len(summed_usage[owner]) > 1 and max(summed_usage[owner]) <= 500]
        self.check("Python", "nonempty_r5_query_scenarios",
                   not all((verified, outstanding_ids, above_average, unresolved["general"], unresolved["bill"],
                            above_threshold, combined_only)))
        self.check("Python", "selective_r6_day_supported",
                   not (0 < len(selected_receipts) <= 3) or len({row["posted_at"][:10] for row in self.tables["payment"]}) < 10)
        queries = {
            "Q01_Q03": {"reserved": RESERVED, "matches": 0},
            "Q04": {"bills": len(verified), "november_bills": monthly_count},
            "Q05": {"bills": len(outstanding_ids), "unpaid_positive": counts["unpaid_positive_bills"],
                    "partial": counts["partial_bills"], "ids": outstanding_ids},
            "Q06": {"month": MONTH, "bills": len(above_average), "average_kwh": str(month_total / monthly_count),
                    "sum_kwh": str(month_total), "cohort_bills": monthly_count, "ids": above_average},
            "Q07": {"consumers": len(unresolved["general"] | unresolved["bill"]),
                    "general": sorted(unresolved["general"]), "bill": sorted(unresolved["bill"]),
                    "intersection": sorted(unresolved["general"] & unresolved["bill"])},
            "Q08": {"month": MONTH, "threshold_kwh": 500, "consumers": len(above_threshold),
                    "totals_kwh": {owner: str(value) for owner, value in sorted(above_threshold.items())},
                    "qualify_only_combined": {owner: [str(kwh) for kwh in summed_usage[owner]] for owner in combined_only}},
            "R6": {"local_date": "2026-11-19", "from_utc": str(RANGE_START), "until_utc_exclusive": str(RANGE_END),
                   "payments": len(selected_receipts), "receipts": selected_receipts, "cohort_payments": len(self.tables["payment"])},
            "complaints": {"status": dict(complaint_states), "ownership": dict(ownership_paths),
                           "multiple_complaints": sum(value > 1 for value in owner_complaints.values()),
                           "no_complaints": len(consumer_ids - owner_complaints.keys())},
        }
        return metrics, queries


def distribution(owners, consumer_ids):
    return (len(consumer_ids - owners.keys()), sum(count == 1 for count in owners.values()),
            sum(count > 1 for count in owners.values()))


def row_export(columns):
    queries = []
    for name, fields in columns.items():
        ordering = "meter_id, reading_month" if name == "meter_reading" else f"{name}_id"
        queries.append(f"SELECT 'ROW', '{name}', JSON_ARRAY({', '.join(fields)}) FROM {name} ORDER BY {ordering};")
    return "\n".join(queries) + "\n"


def results(phase, raw, columns):
    audit = Audit(phase, columns)
    audit.collect(raw)
    metrics, query_expectations = audit.analyze()
    errors = [row for row in audit.checks if row[3]]
    require(not errors, f"{phase}: failed integrity assertions: {errors}")
    return audit, metrics, query_expectations


def schedule_evidence(phase, lines):
    published = {}
    for marker in ("TARIFF_BEFORE", "TARIFF_AFTER"):
        rows = [tuple(line.split("\t")[1:]) for line in lines if line.startswith(marker + "\t")]
        require(len(rows) == 72 and all(period == applied for _, period, applied in rows),
                f"{phase}: historical schedule selection does not match bill months")
        published[marker] = rows
    require(published["TARIFF_BEFORE"] == published["TARIFF_AFTER"], f"{phase}: later tariff changed applicability")
    require("R4_APPEND_OK" in lines, f"{phase}: tariff append cutoff was not checked")
    return [(phase, bid, period, before, after)
            for (bid, period, before), (_, _, after) in zip(published["TARIFF_BEFORE"], published["TARIFF_AFTER"])]


def current_schema(client, mode):
    snapshot = metadata(client)
    require(snapshot == (R3 / f"R3_METADATA_{mode.upper()}.tsv").read_text(),
            f"{mode}: schema differs from executed R3 baseline. Stop and inspect.")
    verify_metadata(snapshot)
    return snapshot


def load_and_verify_evidence(output, load):
    mysql = "/opt/homebrew/opt/mysql@8.4/bin/mysql"
    clients = {}
    access = []
    schemas = {}
    for mode, (schema, owner, runtime) in TARGETS.items():
        for suffix, account, is_runtime in (("", owner, False), ("-run", runtime, True)):
            client = Client([mysql, "--no-defaults", f"--login-path=voltledger-v2-{mode}{suffix}",
                             "--socket=/tmp/mysql.sock"], schema, account)
            session = preflight(client, is_runtime, allow_test_index=mode == "test" and not is_runtime and not load)
            if not is_runtime:
                clients[mode] = client
                schemas[mode] = current_schema(client, mode)
                if load:
                    empty(client)
                access.append((mode, *session, digest(schemas[mode]), "all tables empty" if load else "verify-only"))
            else:
                access.append((mode, *session, "verified with owner", "read/execute identity"))
    require(schemas["test"] == schemas["dev"], "V2 test and development metadata differ")
    columns = defaultdict(list)
    for line in schemas["test"].splitlines():
        if line.startswith("COLUMN\t"):
            _, table, _, name, *_ = line.split("\t")
            columns[table].append(name)

    output.mkdir(parents=True, exist_ok=True)
    seed = SQL.read_text()
    audit_sql = AUDIT.read_text() + "\n" + row_export(columns)
    read_sql = ("SET SESSION time_zone = '+00:00';\n"
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\n"
                "START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;\n"
                + audit_sql + "\nROLLBACK;")
    historical = []
    verified = []
    events = []
    if load:
        # Verify inside a transaction on test before committing any canonical rows.
        writes, ending = seed.rsplit("\nCOMMIT;\n", 1)
        require(ending.startswith("DO RELEASE_LOCK"), "Unexpected canonical seed transaction ending")
        raw = clients["test"].query(writes + "\n" + audit_sql + "\nROLLBACK;\n"
                                    "DO RELEASE_LOCK(@vl_r4_lock);\nSELECT 'R4_REHEARSAL_ROLLED_BACK';")
        markers = {"R4_TARGET_OK", "R4_LOCK_OK", "R4_EMPTY_OK", "R4_APPEND_OK", "R4_REHEARSAL_ROLLED_BACK"}
        lines = raw.splitlines()
        require(markers <= set(lines), "Test rehearsal did not reach rollback")
        historical.extend(schedule_evidence("test_rehearsal", lines))
        body = "\n".join(line for line in lines if line not in markers and not line.startswith("TARIFF_"))
        verified.append(results("test_rehearsal", body, columns))
        empty(clients["test"])
        events.append(("test_rehearsal", "rollback", "PASS", "Fixture audited before rollback. All seven tables remained empty."))

    for mode, client in clients.items():
        if load:
            empty(client)
            markers = client.query(seed).splitlines()
            require(markers[-1] == "R4_SEED_COMMITTED", f"{mode}: seed commit marker missing")
            historical.extend(schedule_evidence(mode, markers))
            events.append((mode, "load", "PASS", f"Committed exact SQL SHA-256 {sha256(SQL.read_bytes()).hexdigest()}"))
        audited = results(mode, client.query(read_sql), columns)
        if verified:
            require(audited[0].fingerprints() == verified[0][0].fingerprints()
                    and audited[1:] == verified[0][1:], f"{mode}: fixture or financial parity mismatch")
        if load:
            rejected = client.run(seed)
            error = re.search(r"ERROR (\d+)", rejected.stderr)
            markers = rejected.stdout.splitlines()
            require(rejected.returncode != 0 and error and error[1] == "3141"
                    and markers == ["R4_TARGET_OK", "R4_LOCK_OK"], f"{mode}: repeated seed did not fail at emptiness guard")
            unchanged = Audit(mode, columns)
            unchanged.collect(client.query(read_sql))
            require(unchanged.fingerprints() == audited[0].fingerprints(), f"{mode}: repeat attempt changed persisted rows")
            events.append((mode, "repeat_load", "PASS", "MySQL 3141 at emptiness guard. All seven fingerprints unchanged."))
        require(current_schema(client, mode) == schemas[mode], f"{mode}: R3 metadata changed")
        events.append((mode, "schema_and_snapshot", "PASS", "R3 metadata and canonical row snapshot verified."))
        verified.append(audited)

    audit, metrics, query_expectations = verified[-1]
    fingerprint_rows = []
    for inspected, _, _ in verified:
        items = inspected.fingerprints()
        fingerprint_rows.extend((inspected.phase, *item) for item in items)
        fingerprint_rows.append((inspected.phase, "ALL", sum(count for _, count, _ in items),
                                 digest("".join(f"{name}\t{count}\t{hash_}\n" for name, count, hash_ in items))))
    tsv(output / "R4_FIXTURE_FINGERPRINTS.tsv", ("snapshot", "relation", "rows", "sha256"), fingerprint_rows)
    tsv(output / "R4_DATASET_ASSERTIONS.tsv", ("snapshot", "source", "rule", "violations", "detail"),
        (row for inspected, _, _ in verified for row in inspected.checks))
    tsv(output / "R4_BILLING_COMPARISON.tsv",
        ("snapshot", "bill_id", "meter_id", "opening_month", "closing_month", "opening_kwh", "closing_kwh",
         "used_kwh", "tariff_effective_month", "expected_inr", "posted_inr", "difference_inr", "result"),
        (row for inspected, _, _ in verified for row in inspected.bill_checks))
    tsv(output / "R4_SLAB_COMPARISON.tsv",
        ("snapshot", "bill_id", "slab", "tariff_effective_month", "lower_kwh", "upper_kwh", "rate_inr_per_kwh",
         "expected_allocated_kwh", "mysql_allocated_kwh", "expected_rounded_inr", "mysql_rounded_inr", "result"),
        (row for inspected, _, _ in verified for row in inspected.slab_checks))
    tsv(output / "R4_FINANCIAL_RECONCILIATION.tsv", ("snapshot", "metric", "independent_value", "mysql_value", "result"),
        ((inspected.phase, name, expected, inspected.sql_metrics[name], "PASS")
         for inspected, ledger, _ in verified for name, expected in ledger.items()))
    tsv(output / "R4_LOAD_AND_REPLAY.tsv", ("target", "operation", "result", "detail"), events)
    tsv(output / "R4_ACCESS_AND_SCHEMA.tsv",
        ("target", "schema", "identity", "version", "fk_checks", "unique_checks", "partial_revokes", "role",
         "grant_pattern", "privileges", "protected_schema_denials", "r3_metadata_sha256", "initial_check"), access)
    if historical:
        tsv(output / "R4_HISTORICAL_TARIFF.tsv",
            ("snapshot", "bill_id", "opening_month", "effective_month_before_append", "effective_month_after_append"), historical)
    (output / "R4_EXPECTED_QUERY_COUNTS.json").write_text(json.dumps(query_expectations, indent=2) + "\n")
    print(f"R4 verified {len(audit.tables['bill'])} bills, {sum(audit.counts.values())} rows and "
          f"{len(audit.checks)} assertions per snapshot with zero violations.")
    print("Verified phases: " + ", ".join(inspected.phase for inspected, _, _ in verified))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--load", action="store_true", help="rehearse and load empty V2 test and development schemas")
    args = parser.parse_args()
    load_and_verify_evidence(args.output, args.load)


if __name__ == "__main__":
    main()
