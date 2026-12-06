#!/usr/bin/env python3
"""Run the test-only O01 index comparison and restore the approved D2 schema."""

import argparse
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import shutil
from statistics import median
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VERIFY = ROOT / "database/verification"
D4 = runpy.run_path(str(VERIFY / "verify_seed_data.py"))
EVIDENCE = ROOT / "docs/evidence/database"
SOURCE = HERE / "O01_payment_date_range.sql"
CREATE = HERE / "O01_create_test_index.sql"
DROP = HERE / "O01_drop_test_index.sql"
KEY = "ix_payments_posted_at"
WARMUPS, MEASURED = 3, 9
APPROVED_HASH = "916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e"
INDEX_METADATA = f"INDEX\tpayments\t{KEY}\t1\t1\tposted_at\tNULL\tNULL\tYES\tBTREE"


def require(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, observed {actual!r}")


def mysql(mode, source, headings=True):
    binary = shutil.which("mysql") or "/opt/homebrew/opt/mysql@8.4/bin/mysql"
    schema = D4["TARGETS"][mode][0]
    arguments = [binary, f"--login-path=voltledger-d2-{mode}", "--protocol=SOCKET", "--socket=/tmp/mysql.sock",
                 f"--database={schema}", "--batch", "--raw", "--skip-force", "--skip-reconnect",
                 "--column-names" if headings else "--skip-column-names"]
    sql = "SET SESSION time_zone = '+00:00';\nSET SESSION information_schema_stats_expiry = 0;\n" + source
    result = subprocess.run(arguments, input=sql, text=True, capture_output=True)
    if result.returncode or result.stderr:
        raise RuntimeError(f"{mode} MySQL execution (exit {result.returncode}): {result.stderr.strip()}")
    return result.stdout


def verify_metadata(mode, extra_index=False):
    actual = mysql(mode, (VERIFY / "verify_schema.sql").read_text(), headings=False)
    expected = (EVIDENCE / "D2_SCHEMA_METADATA.tsv").read_text()
    if extra_index:
        lines = actual.splitlines()
        require(lines.count(INDEX_METADATA), 1, "exact candidate secondary key metadata")
        lines.remove(INDEX_METADATA)
        actual = "\n".join(lines) + "\n"
    require(sha256(actual.encode()).hexdigest(), sha256(expected.encode()).hexdigest(), f"{mode} D2 structure")


def approved_table_hashes():
    rows = (EVIDENCE / "D4_DEVELOPMENT_PARITY.tsv").read_text().splitlines()
    expected = {}
    for line in rows:
        if line.startswith("TABLE\t"):
            _, table, count, digest = line.split("\t")
            if table in expected:
                require((int(count), digest), expected[table], f"approved D4 parity for {table}")
            expected[table] = int(count), digest
    require(len(expected), 13, "approved D4 relation count")
    return expected


def verify_fixture(mode, approved):
    rows, counts, fingerprint, hashes, session = D4["collect"](mode)
    require({table: (count, hashes[table].hexdigest()) for table, count in counts.items()}, approved,
            f"{mode} 13 core content fingerprints")
    require(fingerprint, APPROVED_HASH, f"{mode} combined D4 content fingerprint")
    require(sum(counts.values()), 532, f"{mode} fixture rows")
    require("ONLY_FULL_GROUP_BY" in session[5].split(","), True, f"{mode} analytical SQL mode")
    billed = sum(Decimal(row["posted_total_inr"]) for row in rows["bills"])
    paid = sum(Decimal(row["posted_inr"]) for row in rows["payments"])
    ledger = billed, paid, billed - paid
    require(ledger, (Decimal("43319.96"), Decimal("21387.54"), Decimal("21932.42")), f"{mode} ledger")
    print(f"FIXTURE\t{mode}\t{sum(counts.values())}\t{counts['payments']} payments\t{fingerprint}")
    for table, count in counts.items():
        print(f"RELATION\t{mode}\t{table}\t{count}\t{hashes[table].hexdigest()}")
    print(f"LEDGER_INR\t{mode}\t" + "\t".join(f"{value:.2f}" for value in ledger))
    return rows["payments"]


def independently_expected(payments):
    business_date = date(2026, 11, 20)
    ist = timezone(timedelta(hours=5, minutes=30))
    start = datetime.combine(business_date, time.min, ist).astimezone(timezone.utc)
    finish = start + timedelta(days=1)
    amounts = [Decimal(row["posted_inr"]) for row in payments
               if start <= datetime.fromisoformat(row["posted_at"]).replace(tzinfo=timezone.utc) < finish]
    require((len(amounts), sum(amounts)), (2, Decimal("931.04")), "independent local-day ledger")
    return len(amounts), sum(amounts)


def validate_scope():
    row = mysql("test", "SELECT DATABASE(), CURRENT_USER(), VERSION(), "
                "@@session.foreign_key_checks, @@session.sql_mode;", headings=False).strip().split("\t")
    require(row[:4], ["voltledger_test", "voltledger_test@localhost", "8.4.13", "1"], "write scope")
    require(bool({"STRICT_TRANS_TABLES", "STRICT_ALL_TABLES"}.intersection(row[4].split(","))), True,
            "strict mode")
    require(mysql("test", "SELECT COUNT(*) FROM information_schema.STATISTICS "
                  "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='payments' "
                  "AND SEQ_IN_INDEX=1 AND COLUMN_NAME='posted_at';", headings=False).strip(),
            "0", "date-leading index absent before O01")


def explain_row(raw):
    header, row = raw.splitlines()
    return dict(zip(header.split("\t"), row.split("\t")))


def iterator_metrics(plan):
    pattern = r"\(actual time=([\d.eE+-]+)\.\.([\d.eE+-]+) rows=([\d.eE+-]+) loops=(\d+)\)"
    matches = re.findall(pattern, plan)
    if len(matches) < 2:
        raise ValueError(f"Expected aggregate and physical access iterators:\n{plan}")
    root, leaf = matches[0], matches[-1]
    return Decimal(root[1]), Decimal(leaf[2]), int(leaf[3])


def phase(label, query, expected, record):
    inventory = mysql("test", (VERIFY / "verify_optimization.sql").read_text())
    analyze_table = mysql("test", "ANALYZE TABLE payments;")
    require(analyze_table.splitlines()[-1].split("\t")[-2:], ["status", "OK"], f"{label} statistics refresh")
    result = mysql("test", query)
    require(result.splitlines(), ["payment_count\trevenue_inr", f"{expected[0]}\t{expected[1]:.2f}"], f"{label} SQL result")
    traditional = mysql("test", "EXPLAIN FORMAT=TRADITIONAL " + query)
    json_raw = mysql("test", "EXPLAIN FORMAT=JSON " + query)
    json.loads(json_raw.split("\n", 1)[1].strip())
    actual = mysql("test", "EXPLAIN ANALYZE " + query)
    repeated = mysql("test", ("EXPLAIN ANALYZE " + query + "\n") * (WARMUPS + MEASURED))
    plans = repeated.split("EXPLAIN\n")[1:]
    require(len(plans), WARMUPS + MEASURED, f"{label} timed executions")
    metrics = [iterator_metrics(plan) for plan in plans]
    measured = metrics[WARMUPS:]
    elapsed, actual_rows, loops = iterator_metrics(actual)
    require({(rows, count) for _, rows, count in measured}, {(actual_rows, loops)}, f"{label} stable iterator counts")
    plan = explain_row(traditional)
    if record:
        sections = (("Index inventory and fixture controls", inventory), ("ANALYZE TABLE", analyze_table),
                    ("Query result", result), ("Traditional EXPLAIN", traditional),
                    ("EXPLAIN FORMAT=JSON", json_raw), ("EXPLAIN ANALYZE", actual))
        text = f"O01 {label} | voltledger_test\n"
        if label == "AFTER":
            text += "\nExecuted CREATE INDEX\n" + CREATE.read_text().rstrip() + "\n"
        for name, value in sections:
            text += f"\n{name}\n{value.rstrip()}\n"
        (EVIDENCE / f"D6_O01_{label}.txt").write_text(text)
    print("\t".join(["PLAN", label, *(plan[key] for key in ("type", "possible_keys", "key", "key_len", "rows", "filtered")),
                     str(actual_rows), str(loops), str(elapsed), str(median(time_ms for time_ms, _, _ in measured))]))
    return plan, actual_rows, loops, result, metrics


def run(record):
    approved = approved_table_hashes()
    query = "\n".join(line for line in SOURCE.read_text().splitlines() if not line.startswith("--"))
    require(query.count(";"), 1, "one canonical revenue statement")
    print(f"QUERY_SHA256\t{sha256(SOURCE.read_bytes()).hexdigest()}")
    verify_metadata("test")
    verify_metadata("dev")
    validate_scope()
    payments = verify_fixture("test", approved)
    verify_fixture("dev", approved)
    expected = independently_expected(payments)
    print(f"EXPECTED_RESULT\t2026-11-20 IST\t{expected[0]}\t{expected[1]:.2f}")
    print("PLAN_FIELDS\tphase\ttype\tpossible_keys\tkey\tkey_len\testimated_rows\tfiltered_pct"
          "\tactual_access_rows\tactual_access_loops\titerator_ms_single\titerator_ms_median")

    before = phase("BEFORE", query, expected, record)
    created = False
    try:
        mysql("test", CREATE.read_text())
        created = True
        verify_metadata("test", extra_index=True)
        after = phase("AFTER", query, expected, record)
        require(after[3], before[3], "identical O01 results")
        print("RESULT_PARITY\tMATCH")
        if record:
            timing = ["phase\trun\twarmup\taggregate_last_row_ms\taccess_iterator_rows\taccess_iterator_loops"]
            for label, data in (("BEFORE", before), ("AFTER", after)):
                timing.extend(f"{label}\t{run_no}\t{'yes' if run_no <= WARMUPS else 'no'}\t{elapsed}\t{rows}\t{loops}"
                              for run_no, (elapsed, rows, loops) in enumerate(data[4], 1))
            (EVIDENCE / "D6_O01_TIMINGS.tsv").write_text("\n".join(timing) + "\n")
    finally:
        if created:
            mysql("test", DROP.read_text())
            print(f"CLEANUP\t{KEY}\tremoved from voltledger_test")
        verify_metadata("test")
        verify_metadata("dev")
        print("D2_METADATA\ttest and development\tMATCH")
        verify_fixture("test", approved)
        verify_fixture("dev", approved)

    require((after[0]["type"], after[0]["key"]), ("range", KEY), "natural indexed access on the academic fixture")
    require(after[1] * after[2] < before[1] * before[2], True, "reduced actual access-iterator rows")
    print("PASS\tnatural range access, fewer iterator rows, identical results, and preserved core schema/data")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="write genuine phase outputs and timings to evidence")
    run(parser.parse_args().record)
