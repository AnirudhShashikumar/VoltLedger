#!/usr/bin/env python3
"""Measure O01 on the canonical V2 test schema and restore the R3 index inventory."""

import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median
import subprocess
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "verification"))
from verify_assessed_queries import MYSQL, load_approved_baseline, snapshot, split_bundle
from verify_demo_data import RANGE_END, RANGE_START, current_schema, digest, tsv
from verify_r3 import Client, TARGETS, metadata, preflight, require


KEY = "ix_payment_posted_at"
METADATA_ROW = f"INDEX\tpayment\t{KEY}\t1\t1\tposted_at\tNULL\tNULL\tYES\tBTREE"
WARMUPS, SAMPLES = 3, 9
PORTFOLIO_SHA256 = "089603e218e3440cf2e75f9ce9a8a7f76734d2d0e438b1df5b970145e1daaf68"
CONTEXT = """SELECT DATABASE() AS active_schema, CURRENT_USER() AS effective_account,
       VERSION() AS mysql_version, CONNECTION_ID() AS connection_id,
       @@session.time_zone AS session_zone, @@session.sql_mode AS sql_mode;
SHOW VARIABLES WHERE Variable_name IN ('optimizer_switch', 'eq_range_index_dive_limit',
    'innodb_stats_persistent', 'innodb_stats_persistent_sample_pages');"""
STATS = "ANALYZE NO_WRITE_TO_BINLOG TABLE payment;\nSHOW INDEX FROM payment;"
INDEX_CATALOG = """SELECT TABLE_NAME, INDEX_NAME, NON_UNIQUE, SEQ_IN_INDEX, COLUMN_NAME,
       EXPRESSION, SUB_PART, IS_VISIBLE, INDEX_TYPE
FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;"""
COUNTERS = """SET SESSION information_schema_stats_expiry = 0;
SELECT TABLE_NAME, AUTO_INCREMENT FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() ORDER BY TABLE_NAME;"""


def statement(name):
    source = (HERE / name).read_text()
    sql = "\n".join(line for line in source.splitlines() if not line.startswith("--"))
    require(sql.count(";") == 1 and sql.endswith(";"), f"Expected one statement in {name}")
    return sql


def client(mode, runtime=False):
    schema, owner, reader = TARGETS[mode]
    path = f"voltledger-v2-{mode}" + ("-run" if runtime else "")
    return Client([MYSQL, "--no-defaults", f"--login-path={path}", "--socket=/tmp/mysql.sock"],
                  schema, reader if runtime else owner)


def preservation(stage, approved, clients, rows, checks):
    observed = {}
    for mode, (owner, reader) in clients.items():
        schema = current_schema(owner, mode)
        tables, hashes, combined = snapshot(reader, schema, f"R6 {mode} {stage}", approved)
        ids = owner.query(COUNTERS)
        observed[mode] = (schema, tables, ids)
        rows.extend((mode, stage, *row) for row in [*hashes, ("ALL", 300, combined)])
        checks.append((f"{mode}_{stage}_metadata", digest(schema)))
        checks.append((f"{mode}_{stage}_auto_increment", ids.replace("\t", "=").replace("\n", ", ")))
    return observed


def expected_receipts(tables):
    matches = sorted((row["receipt_ref"], row["posted_at"], row["amount_inr"])
                     for row in tables["payment"]
                     if RANGE_START <= datetime.fromisoformat(row["posted_at"]) < RANGE_END)
    total = sum(Decimal(row[2]) for row in matches)
    require(([ref for ref, _, _ in matches], total) == (["VL-R4-R021"], Decimal("3024.83")),
            "The independently filtered payment snapshot differs from the approved candidate")
    return matches, total


def phase(prefix, query, receipts):
    timed = "\n".join(f"EXPLAIN ANALYZE {query}" for _ in range(WARMUPS + SAMPLES))
    return {f"{prefix}_{name}": command for name, command in (
        ("stats", STATS), ("traditional", f"EXPLAIN FORMAT=TRADITIONAL {query}"),
        ("json", f"EXPLAIN FORMAT=JSON {query}"), ("tree", f"EXPLAIN ANALYZE {query}"),
        ("result", query), ("receipts", receipts), ("samples", timed),
    )}


def execute(owner, query, receipts, baseline, output):
    create = statement("O01_create_test_index.sql")
    drop = statement("O01_drop_test_index.sql")
    sections = {"session": CONTEXT, **phase("before", query, receipts),
                "create": f"{create}\nSHOW INDEX FROM payment WHERE Key_name = '{KEY}';",
                "indexed_catalog": INDEX_CATALOG, **phase("after", query, receipts),
                "cleanup": f"{drop}\nSHOW INDEX FROM payment;"}
    preamble = ("SET SESSION time_zone = '+00:00';\nSET SESSION information_schema_stats_expiry = 0;\n"
                "SET SESSION lock_wait_timeout = 5;\n")
    batch = preamble + "\n".join(f"SELECT '__R6_{name}__' AS r6_section;\n{sql}"
                                for name, sql in sections.items())
    try:
        result = subprocess.run([*owner.command, "--column-names", "--unbuffered"], input=batch,
                                capture_output=True, text=True, timeout=45, check=False)
        if result.returncode:
            (output / "R6_O01_INTERRUPTED.txt").write_text(result.stdout)
            raise RuntimeError(f"Test-only O01 batch failed: {result.stderr.strip()}")
    finally:
        remaining = metadata(owner)
        if remaining != baseline:
            only_trial = Counter(remaining.splitlines()) == Counter(baseline.splitlines()) + Counter([METADATA_ROW])
            if only_trial:
                owner.query("SET SESSION lock_wait_timeout = 5;\n" + drop)
            require(metadata(owner) == baseline, "R6 could not restore the original test metadata")
    parts = re.split(r"(?m)^r6_section\n__R6_(\w+)__\n", result.stdout)
    parsed = {name: value.rstrip() for name, value in zip(parts[1::2], parts[2::2])}
    require(not parts[0] and list(parsed) == list(sections), "Incomplete session evidence")
    return parsed


def plan_metrics(trace):
    nodes = re.findall(r"\(actual time=([\d.eE+-]+)\.\.([\d.eE+-]+) rows=([\d.eE+-]+) loops=(\d+)\)", trace)
    require(len(nodes) >= 2 and "Aggregate:" in trace and "scan on payment" in trace, "Missing O01 iterators")
    first, last, result_rows, aggregate_loops = nodes[0]
    access_first, access_last, access_rows, access_loops = nodes[-1]
    require((result_rows, aggregate_loops) == ("1", "1"), "Expected one aggregate result row")
    return (Decimal(access_rows), int(access_loops), Decimal(access_first), Decimal(access_last),
            Decimal(first), Decimal(last))


def inspect_phase(output, evidence, label, query, expected, rows):
    stats, traditional, raw_json, tree, result, receipts, samples = (
        evidence[f"{label}_{name}"] for name in ("stats", "traditional", "json", "tree", "result", "receipts", "samples"))
    require("\tanalyze\tstatus\tOK\n" in stats, f"{label}: statistics refresh")
    headings, values = traditional.splitlines()
    plan = dict(zip(headings.split("\t"), values.split("\t")))
    json.loads(raw_json.split("\n", 1)[1])
    receipt_rows, total = expected
    actual_count, actual_total = result.splitlines()[1].split("\t")
    require((int(actual_count), Decimal(actual_total)) == (len(receipt_rows), total), f"{label}: financial parity")
    actual_receipts = [tuple(line.split("\t")) for line in receipts.splitlines()[1:]]
    require([(ref, datetime.fromisoformat(ts), Decimal(amount)) for ref, ts, amount in actual_receipts]
            == [(ref, datetime.fromisoformat(ts), Decimal(amount)) for ref, ts, amount in receipt_rows],
            f"{label}: canonical receipt parity")

    access, loops, *times = plan_metrics(tree)
    trials = [plan_metrics(text) for text in samples.split("EXPLAIN\n")[1:]]
    require(len(trials) == WARMUPS + SAMPLES and all(item[:2] == (access, loops) for item in trials),
            f"{label}: repeated execution and access verification")
    rows.extend((label, i, "yes" if i <= WARMUPS else "no", *trial) for i, trial in enumerate(trials, 1))

    note = [("Session and optimizer settings", evidence["session"]), ("Exact measured SQL", query),
            ("Statistics refresh and SHOW INDEX", stats), ("Traditional EXPLAIN", traditional),
            ("JSON EXPLAIN", raw_json), ("EXPLAIN ANALYZE", tree), ("Query result", result),
            ("Matching receipt", receipts)]
    if label == "after":
        note[2:2] = [("Executed CREATE INDEX", statement("O01_create_test_index.sql")),
                     ("Created index shown by MySQL", evidence["create"])]
    (output / f"R6_O01_{label.upper()}.txt").write_text(f"O01 {label} | voltledger_v2_test\n\n" +
                                                       "\n\n".join(f"{key}\n{value}" for key, value in note) + "\n")
    return plan, access * loops, result, receipts, median(trial[-1] for trial in trials[WARMUPS:]), (access, loops, *times)


def run(output):
    output.mkdir(parents=True, exist_ok=True)
    approved = load_approved_baseline()
    require(split_bundle()[2] == PORTFOLIO_SHA256, "The verified R5 bundle changed")
    clients = {mode: (client(mode), client(mode, runtime=True)) for mode in TARGETS}
    checks, fingerprints, timings = [], [], []
    for mode, (owner, reader) in clients.items():
        grants = preflight(owner, runtime=False, allow_test_index=mode == "test")
        require(("INDEX" in grants[8].split(",")) == (mode == "test"), f"Unexpected INDEX scope for {mode}")
        checks.extend(((f"{mode}_owner_preflight", " | ".join(grants)),
                       (f"{mode}_runtime_preflight", " | ".join(preflight(reader, runtime=True)))))
    before = preservation("before", approved, clients, fingerprints, checks)
    test_schema, test_tables, _ = before["test"]
    expected = expected_receipts(test_tables)
    index_rows = [line for line in test_schema.splitlines() if line.startswith("INDEX\t")]
    require(not any(row.split("\t")[1:2] == ["payment"] and row.split("\t")[4:6] == ["1", "posted_at"]
                    for row in index_rows), "A payment date-leading index already exists")

    source = HERE / "O01_payment_date_range.sql"
    query = statement(source.name)
    predicate = query.split("\nFROM payment\n", 1)[1]
    require(predicate == (f"WHERE posted_at >= TIMESTAMP '{RANGE_START}'\n"
                          f"  AND posted_at <  TIMESTAMP '{RANGE_END}';"), "Unexpected O01 predicate")
    receipts = f"SELECT receipt_ref, posted_at, amount_inr FROM payment\n{predicate.removesuffix(';')}\nORDER BY receipt_ref;"
    evidence = execute(clients["test"][0], query, receipts, test_schema, output)
    trial_catalog = Counter("INDEX\t" + line for line in evidence["indexed_catalog"].splitlines()[1:])
    require(trial_catalog == Counter(index_rows) + Counter([METADATA_ROW]), "Trial must add exactly one index")
    after = preservation("after", approved, clients, fingerprints, checks)
    require(before == after, "Physical metadata, canonical rows or sequence state changed")

    data = {label: inspect_phase(output, evidence, label, query, expected, timings)
            for label in ("before", "after")}
    original, indexed = data["before"], data["after"]
    require(original[2:4] == indexed[2:4], "Before and after results are not identical")
    checks.extend((("query_sha256", sha256(source.read_bytes()).hexdigest()),
                   ("r5_bundle_sha256", PORTFOLIO_SHA256), ("result_parity", "MATCH"),
                   ("candidate", "1 receipt, VL-R4-R021, INR 3024.83"),
                   ("ledger_inr", "billed 71812.43 / paid 44104.63 / outstanding 27707.80"),
                   ("cleanup", "17 original indexes, 13 unique; metadata, 300 rows and sequences unchanged")))
    tsv(output / "R6_FIXTURE_PRESERVATION.tsv", ("target", "stage", "relation", "rows", "sha256"), fingerprints)
    tsv(output / "R6_O01_EXECUTION.tsv", ("check", "detail"), checks)
    tsv(output / "R6_O01_METRICS.tsv", ("phase", "access_type", "possible_keys", "selected_key", "key_length_bytes",
                                       "estimated_rows", "filtered_pct", "actual_access_rows", "actual_access_loops",
                                       "access_first_ms", "access_last_ms", "aggregate_first_ms", "aggregate_last_ms",
                                       "median_aggregate_last_ms"),
        ((label, *(plan[key] for key in ("type", "possible_keys", "key", "key_len", "rows", "filtered")), *single, midpoint)
         for label, (plan, _, _, _, midpoint, single) in data.items()))
    tsv(output / "R6_O01_TIMINGS.tsv", ("phase", "run", "warmup", "access_rows", "access_loops", "access_first_ms",
                                       "access_last_ms", "aggregate_first_ms", "aggregate_last_ms"), timings)
    (output / "R6_O01_CLEANUP.txt").write_text(f"Executed on the test owner connection\n{statement('O01_drop_test_index.sql')}\n\n"
                                               f"SHOW INDEX FROM payment after cleanup\n{evidence['cleanup']}\n")
    print(f"O01 actual access rows: {original[1]} → {indexed[1]}; median ms: {original[4]} → {indexed[4]}")
    print(f"O01 selected key: {original[0]['key']} → {indexed[0]['key']}")
    print("Result and receipt parity passed. Test cleanup and development preservation passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Directory for observed optimization evidence")
    run(parser.parse_args().output)
