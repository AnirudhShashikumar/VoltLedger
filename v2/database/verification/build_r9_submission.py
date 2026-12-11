#!/usr/bin/env python3
"""Assemble the portable submission SQL from the approved V2 sources."""

import argparse
from hashlib import sha256
from pathlib import Path

from verify_assessed_queries import split_bundle


DATABASE = Path(__file__).resolve().parents[1]
PREFLIGHT = """SET @r9_target_error = CASE
    WHEN DATABASE() IS NULL THEN 'No default schema selected'
    WHEN NOT REGEXP_LIKE(VERSION(), '^8[.]4[.]') THEN 'MySQL 8.4 is required'
    WHEN SUBSTRING_INDEX(CURRENT_USER(), '@', 1) = 'root' THEN 'Use the scoped non-root account'
    WHEN @@SESSION.autocommit <> 1 THEN 'Use a fresh autocommit session'
    WHEN @@SESSION.foreign_key_checks <> 1 OR @@SESSION.unique_checks <> 1
        THEN 'Foreign-key and unique checks must be enabled'
    WHEN EXISTS (SELECT 1 FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE())
      OR EXISTS (SELECT 1 FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE())
      OR EXISTS (SELECT 1 FROM information_schema.EVENTS WHERE EVENT_SCHEMA = DATABASE())
      OR EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA = DATABASE())
        THEN 'Selected schema is not empty'
    WHEN NOT EXISTS (
        SELECT 1 FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = DATABASE()
        AND DEFAULT_CHARACTER_SET_NAME = 'utf8mb4' AND DEFAULT_COLLATION_NAME = 'utf8mb4_0900_ai_ci'
    ) THEN 'Use utf8mb4 with utf8mb4_0900_ai_ci for the default schema'
    ELSE NULL
END;

SELECT COALESCE(@r9_target_error, 'R9_TARGET_OK') AS r9_target_status;
SELECT IF(
    @r9_target_error IS NULL, 'PASS',
    JSON_EXTRACT(@r9_target_error, '$')
) AS r9_preflight;

SELECT DATABASE() AS selected_schema, CURRENT_USER() AS authenticated_account,
       VERSION() AS mysql_version, @@SESSION.time_zone AS session_time_zone,
       @@SESSION.sql_mode AS session_sql_mode;"""

FINAL_CHECK = """SELECT COUNT(DISTINCT TABLE_NAME, INDEX_NAME),
       COUNT(DISTINCT CASE WHEN NON_UNIQUE = 0 THEN TABLE_NAME END,
                      CASE WHEN NON_UNIQUE = 0 THEN INDEX_NAME END),
       COUNT(CASE WHEN INDEX_NAME = 'ix_payment_posted_at' THEN 1 END)
INTO @r9_indexes, @r9_unique_indexes, @r9_trial_entries
FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = DATABASE();

SELECT @r9_indexes AS original_indexes, @r9_unique_indexes AS unique_indexes,
       @r9_trial_entries AS remaining_trial_index_entries,
       (SELECT COUNT(*) FROM consumer WHERE consumer_ref = 'VL-R5-CRUD-001') AS remaining_demo_consumers;

SELECT IF(
    @r9_indexes = 17 AND @r9_unique_indexes = 13 AND @r9_trial_entries = 0
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1
    AND (SELECT COUNT(*) FROM consumer) = 18
    AND (SELECT COUNT(*) FROM meter) = 24
    AND (SELECT COUNT(*) FROM meter_reading) = 96
    AND (SELECT COUNT(*) FROM tariff) = 16
    AND (SELECT COUNT(*) FROM bill) = 72
    AND (SELECT COUNT(*) FROM payment) = 54
    AND (SELECT COUNT(*) FROM complaint) = 20
    AND NOT EXISTS (SELECT 1 FROM consumer WHERE consumer_ref = 'VL-R5-CRUD-001')
    AND @r5_inserted_rows = 1 AND @r5_deleted_rows = 1
    AND @r9_before_count = 1 AND @r9_after_count = 1
    AND @r9_before_inr = 3024.83 AND @r9_after_inr = 3024.83,
    'PASS', JSON_EXTRACT('R9 final verification failed', '$')
) AS final_verification;"""


def source(relative):
    return (DATABASE / relative).read_text(encoding="utf-8")


def section(number, name, content):
    return f"-- {number:02d}  {name}\n{content.strip()}\n\n"


def from_marker(text, marker):
    return marker + text.split(marker, 1)[1]


def statements_in_snapshot(sql):
    return (
        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\n"
        "START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;\n"
        + sql.rstrip() + "\nROLLBACK;"
    )


def index_experiment():
    query = source("optimization/O01_payment_date_range.sql")
    start = from_marker(query, "SELECT COUNT(*)").strip()
    where = from_marker(start, "WHERE posted_at").rstrip(";")
    phases = []
    for phase in ("before", "after"):
        sql_into = start.replace("FROM payment", f"INTO @r9_{phase}_count, @r9_{phase}_inr\nFROM payment", 1)
        phases.append(f"""SELECT 'O01_{phase.upper()}' AS r9_step;
ANALYZE NO_WRITE_TO_BINLOG TABLE payment;
SHOW INDEX FROM payment;
EXPLAIN FORMAT=TRADITIONAL {start}
EXPLAIN ANALYZE {start}
{sql_into}
SELECT @r9_{phase}_count AS payment_count, @r9_{phase}_inr AS total_collected_inr;
SELECT receipt_ref, posted_at, amount_inr FROM payment
{where}
ORDER BY posted_at, receipt_ref;""")
    parity = """SELECT @r9_before_count AS before_count, @r9_after_count AS after_count,
       @r9_before_inr AS before_total_inr, @r9_after_inr AS after_total_inr,
       IF(@r9_before_count = @r9_after_count AND @r9_before_inr <=> @r9_after_inr,
          'MATCH', 'DIFFERENT') AS result_parity;"""
    return "\n\n".join((
        query[:query.index("SELECT COUNT(*)")].strip(),
        "-- R6 observed ALL (54 access rows) and range (1 access row). The plans\n"
        "-- below are the fresh observations on this evaluation schema.",
        phases[0],
        source("optimization/O01_create_test_index.sql").strip(),
        phases[1],
        parity,
    ))


def build():
    ddl = source("migrations/001_initial_schema.sql")
    routine_guard = from_marker(source("migrations/002_guarded_operations.sql"), "SELECT IF(")
    routine_guard = routine_guard[:routine_guard.index("SET SESSION sql_mode")]
    routine_guard = routine_guard.replace(
        "DATABASE() IN ('voltledger_v2_test', 'voltledger_v2')", "DATABASE() IS NOT NULL", 1,
    )
    seed = source("seeds/001_demo_data.sql").replace(
        "REGEXP_LIKE(DATABASE(), '^voltledger_v2(_(test|replay))?$', 'c')", "DATABASE() IS NOT NULL", 1,
    )
    crud, reports, _ = split_bundle()
    return "".join((
        section(1, "Electricity Bill Management System | VoltLedger V2 | Team T05", """
-- DBMS (1BCS303), BMS Institute of Technology and Management, 2026-27.
-- MySQL 8.4.13. Use a new connection with a non-root account and an empty
-- default schema reserved for this evaluation. Have an administrator create
-- it first, e.g. CREATE DATABASE academic_billing CHARACTER SET utf8mb4
-- COLLATE utf8mb4_0900_ai_ci, and scope SELECT, INSERT, UPDATE, DELETE,
-- CREATE, REFERENCES, INDEX, CREATE ROUTINE and EXECUTE to that schema.
-- Workbench: select the default schema, enable Run > Stop on Error, and
-- execute the entire script in one connection.
-- CLI: mysql -u your_user -p --database=academic_billing --default-character-set=utf8mb4 --batch --raw --skip-force --skip-reconnect < 04_Complete_SQL_Script.sql
-- Keep stop-on-error enabled for the safety checks and DELIMITER handling.
-- DDL commits implicitly. This script is a fresh installation, and the seed
-- commits separately. If a run fails, close the connection, inspect the
-- target, and use a separately authorized empty schema for a clean retry.
-- The synthetic fixture uses the 9 Dec 2026 end-of-day Asia/Kolkata cutoff
-- for reporting. Stored timestamps and session comparisons use UTC.
"""),
        section(2, "Session configuration", """
SET NAMES utf8mb4 COLLATE utf8mb4_0900_ai_ci;
SET SESSION information_schema_stats_expiry = 0;
SET SESSION div_precision_increment = 4;
""" + from_marker(ddl, "SET SESSION sql_mode").split("\n\nCREATE TABLE", 1)[0]),
        section(3, "Target-schema and emptiness checks", PREFLIGHT),
        section(4, "Seven InnoDB tables", """
-- The definitions below include all seven primary keys, six alternate keys,
-- eight foreign keys, 23 enforced CHECKs and the original indexes.
""" + from_marker(ddl, "CREATE TABLE consumer")),
        section(5, "Constraint and catalog inventory", """
SELECT CONSTRAINT_TYPE, COUNT(*) AS defined_constraints
FROM information_schema.TABLE_CONSTRAINTS
WHERE TABLE_SCHEMA = DATABASE()
GROUP BY CONSTRAINT_TYPE ORDER BY CONSTRAINT_TYPE;
"""),
        section(6, "Approved guarded operations", routine_guard +
                from_marker(source("migrations/002_guarded_operations.sql"), "DELIMITER $$")),
        section(7, "Canonical R4 sample data", seed),
        section(8, "Read-only R4 sample-data and financial verification",
                statements_in_snapshot(source("verification/audit_demo_data.sql"))),
        section(9, "Assessed Q01-Q03 | Transaction-safe INSERT, UPDATE and DELETE", crud),
        section(10, "Assessed Q04-Q08 | Joins, subqueries and aggregate reports",
                statements_in_snapshot(reports)),
        section(11, "O01 | Compare actual optimizer plans and results", index_experiment()),
        section(12, "Remove the trial index and verify cleanup",
                source("optimization/O01_drop_test_index.sql") + "\nSHOW INDEX FROM payment;\n\n" + FINAL_CHECK),
    )).rstrip() + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    payload = build().encode("utf-8")
    with path.open("xb") as output:
        output.write(payload)
    print(f"{len(payload)} bytes  {sha256(payload).hexdigest()}  {path}")
