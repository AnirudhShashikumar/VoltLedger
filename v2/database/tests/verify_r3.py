#!/usr/bin/env python3
"""Apply and verify the R3 migrations through scoped non-root MySQL clients."""

import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from r3_cases import run_cases


BASE = Path(__file__).resolve().parents[2]
ROOT = BASE.parent
NAMES = ("bill", "complaint", "consumer", "meter", "meter_reading", "payment", "tariff")
TARGETS = {
    "test": ("voltledger_v2_test", "voltledger_v2_test", "voltledger_v2_test_run"),
    "dev": ("voltledger_v2", "voltledger_v2", "voltledger_v2_run"),
}
MIGRATIONS = BASE / "database/migrations"
ROUTINES = {"assert_tariff_schedule", "publish_tariff", "record_reading", "issue_bill",
            "post_payment", "file_complaint", "transition_complaint"}
ALT_KEYS = {
    ("consumer", "ak_consumer_ref"): ("consumer_ref",),
    ("meter", "ak_meter_number"): ("meter_number",),
    ("tariff", "ak_tariff_breakpoint"): ("effective_month", "lower_kwh"),
    ("bill", "ak_bill_opening"): ("meter_id", "opening_month"),
    ("bill", "ak_bill_closing"): ("meter_id", "closing_month"),
    ("payment", "ak_payment_receipt"): ("receipt_ref",),
}
FK_PATHS = {
    ("meter", "fk_meter_consumer"): ("consumer", ("consumer_id",), ("consumer_id",)),
    ("meter_reading", "fk_reading_meter"): ("meter", ("meter_id",), ("meter_id",)),
    ("bill", "fk_bill_meter"): ("meter", ("meter_id",), ("meter_id",)),
    ("bill", "fk_bill_opening"): ("meter_reading", ("meter_id", "opening_month"), ("meter_id", "reading_month")),
    ("bill", "fk_bill_closing"): ("meter_reading", ("meter_id", "closing_month"), ("meter_id", "reading_month")),
    ("payment", "fk_payment_bill"): ("bill", ("bill_id",), ("bill_id",)),
    ("complaint", "fk_complaint_consumer"): ("consumer", ("general_consumer_id",), ("consumer_id",)),
    ("complaint", "fk_complaint_bill"): ("bill", ("bill_id",), ("bill_id",)),
}


def require(valid, context):
    if not valid:
        raise ValueError(context)


class Client:
    def __init__(self, command, schema, account):
        self.command = [*command, f"--database={schema}", "--protocol=SOCKET",
                        "--default-character-set=utf8mb4", "--batch", "--raw",
                        "--skip-column-names", "--skip-reconnect", "--skip-force",
                        "--connect-timeout=3"]
        self.schema = schema
        self.account = account

    def run(self, sql):
        return subprocess.run(self.command, input=sql, text=True, capture_output=True, timeout=25)

    def query(self, sql):
        result = self.run(sql)
        if result.returncode:
            raise RuntimeError(f"{self.schema}/{self.account}: {result.stderr.strip()}")
        return result.stdout.strip()


def preflight(client, runtime, *, allow_test_index=False):
    identity = client.query(
        "SELECT DATABASE(), CURRENT_USER(), VERSION(), @@foreign_key_checks, @@unique_checks, "
        "@@GLOBAL.partial_revokes, CURRENT_ROLE();"
    ).split("\t")
    require(identity[:5] == [client.schema, client.account + "@localhost", "8.4.13", "1", "1"]
            and identity[6] == "NONE", f"Unexpected R3 session: {identity!r}")
    visible = client.query("SHOW DATABASES;").splitlines()
    require(set(visible) <= {"information_schema", "performance_schema", client.schema}
            and client.schema in visible, f"Unexpected visible schemas: {visible!r}")

    expected = {"SELECT", "EXECUTE"} if runtime else {
        "SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "REFERENCES", "CREATE ROUTINE", "EXECUTE",
    }
    require(not allow_test_index or (not runtime and (client.schema, client.account) == TARGETS["test"][:2]),
            "Only the isolated test owner may use the experimental INDEX grant")
    allowed = (expected, expected | {"INDEX"}) if allow_test_index else (expected,)
    pattern = client.schema.replace("_", "\\_") if identity[5] == "0" else client.schema
    grants = client.query("SHOW GRANTS;").splitlines()
    granted = None
    identity_suffix = f" TO `{client.account}`@`localhost`"
    for line in grants:
        require(line.endswith(identity_suffix), f"Unexpected grant recipient or grant option for {client.account}")
        statement = line[:-len(identity_suffix)]
        if statement == "GRANT USAGE ON *.*":
            continue
        if statement.endswith(f" ON `{pattern}`.*"):
            permissions = set(statement.removeprefix("GRANT ").split(" ON ", 1)[0].split(", "))
            require(permissions in allowed and granted is None, f"Unexpected privileges for {client.account}")
            granted = permissions
            continue
        # MySQL may grant the definer routine-level ALTER/EXECUTE automatically.
        match = re.fullmatch(r"GRANT (.+) ON PROCEDURE `(\w+)`\.`(\w+)`", statement)
        require(not runtime and match and match[2] == client.schema and match[3] in ROUTINES
                and set(match[1].split(", ")) <= {"ALTER ROUTINE", "EXECUTE"},
                f"Out-of-scope privileges for {client.account}: {statement!r}")
    require(granted is not None, f"Required exact grants are missing for {client.account}")

    other = "voltledger_v2" if client.schema == "voltledger_v2_test" else "voltledger_v2_test"
    denials = []
    for protected in ("voltledger", "voltledger_test", "voltledger_replay", other):
        result = client.run(f"USE {protected};")
        match = re.search(r"ERROR (\d+)", result.stderr)
        require(result.returncode != 0 and match and match[1] in {"1044", "1049"},
                f"Expected isolation from {protected} for {client.account}")
        denials.append(f"{protected}:{match[1]}")
    return [*identity, pattern, ",".join(sorted(granted)), ",".join(denials)]


def inventory(owner):
    counts = owner.query(
        "SELECT (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()), "
        "(SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE()), "
        "(SELECT COUNT(*) FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA = DATABASE());"
    )
    return tuple(map(int, counts.split("\t")))


def install(owner, target, evidence):
    counts = inventory(owner)
    definition = MIGRATIONS / "001_initial_schema.sql"
    operations = MIGRATIONS / "002_guarded_operations.sql"
    require(counts in {(0, 0, 0), (7, 0, 0), (7, len(ROUTINES), 0)},
            f"Unexpected existing objects on {owner.schema}: {counts}. Preservation requires inspection.")
    if counts[0] == 0:
        owner.query(definition.read_text())
    if counts[1] == 0:
        owner.query(operations.read_text())
    require(inventory(owner) == (7, len(ROUTINES), 0), f"Migration inventory on {owner.schema}")
    snapshot = metadata(owner)
    summary = verify_metadata(snapshot)
    (evidence / f"R3_METADATA_{target.upper()}.tsv").write_text(snapshot)
    (evidence / f"R3_SHOW_CREATE_{target.upper()}.tsv").write_text(
        "".join(owner.query(f"SHOW CREATE TABLE {table};") + "\n\n" for table in NAMES)
    )
    return snapshot, summary


def metadata(owner):
    table_metadata = (ROOT / "database/verification/verify_schema.sql").read_text()
    more = """
    SELECT 'GENERATED', TABLE_NAME, COLUMN_NAME, IS_NULLABLE, EXTRA, GENERATION_EXPRESSION
    FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND GENERATION_EXPRESSION <> ''
    ORDER BY TABLE_NAME, ORDINAL_POSITION;
    SELECT 'ROUTINE', ROUTINE_NAME, ROUTINE_TYPE, SQL_DATA_ACCESS, SECURITY_TYPE, SQL_MODE,
           SHA2(ROUTINE_DEFINITION, 256)
    FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA=DATABASE()
    ORDER BY ROUTINE_NAME;
    SELECT 'TRIGGER', TRIGGER_NAME, EVENT_OBJECT_TABLE, EVENT_MANIPULATION, ACTION_TIMING
    FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA=DATABASE() ORDER BY TRIGGER_NAME;
    """
    return owner.query(table_metadata + more) + "\n"


def verify_metadata(snapshot):
    sections = defaultdict(list)
    for line in snapshot.splitlines():
        label, *fields = line.split("\t")
        sections[label].append(tuple(fields))
    require(set(sections) == {"TABLE", "COLUMN", "FK", "CHECK", "INDEX", "GENERATED", "ROUTINE"},
            "Unexpected metadata sections")
    require(set(sections["TABLE"]) == {(name, "InnoDB", "utf8mb4_0900_ai_ci") for name in NAMES},
            "Table count, engine, or collation disagrees with R1")

    diagram = ET.parse(BASE / "docs/diagrams/VoltLedger_V2_Relational_Schema.drawio")
    cells = {cell.attrib["id"]: cell.attrib.get("value") for cell in diagram.iter("mxCell")}
    physical = {f"name-{table}-{column}": kind for table, _, column, kind, *_ in sections["COLUMN"]}
    displayed = {key: value.lower() for key, value in cells.items() if key.startswith("type-")}
    require(len(physical) == 42 and {f"type-{key[5:]}": kind for key, kind in physical.items()} == displayed,
            "Physical columns or types disagree with the native R2 schema")
    fks = defaultdict(list)
    for table, name, column, parent, pk, same_schema, delete, update in sections["FK"]:
        require((same_schema, delete, update) == ("1", "NO ACTION", "NO ACTION"), f"FK policy: {name}")
        fks[(table, name)].append((column, parent, pk))
    require({key: (rows[0][1], tuple(r[0] for r in rows), tuple(r[2] for r in rows))
             for key, rows in fks.items()} == FK_PATHS, "FK target or column order differs from R1")
    require({key for key in cells if key.startswith("fk-F")} == {f"fk-F{i}" for i in range(1, 9)},
            "R2 schema is missing an FK connector")

    primary = {(table, "PRIMARY"): (table + "_id",) for table in NAMES}
    primary[("meter_reading", "PRIMARY")] = ("meter_id", "reading_month")
    unique = defaultdict(list)
    for table, name, non_unique, _, column, expression, prefix, visible, kind in sections["INDEX"]:
        require((expression, prefix, visible, kind) == ("NULL", "NULL", "YES", "BTREE"), f"Index shape: {name}")
        if non_unique == "0":
            unique[(table, name)].append(column)
    require({key: tuple(cols) for key, cols in unique.items()} == {**primary, **ALT_KEYS}, "PK or AK mismatch")
    require(sections["GENERATED"] == [
        ("bill", "closing_month", "NO", "STORED GENERATED", "(`opening_month` + interval 1 month)")
    ], "Generated date mismatch")

    nullable = {("consumer", "contact_email"), ("complaint", "general_consumer_id"),
                ("complaint", "bill_id"), ("complaint", "resolved_at"), ("complaint", "resolution_note")}
    defaults = {("consumer", "status"): "ACTIVE", ("meter", "status"): "ACTIVE", ("complaint", "status"): "OPEN",
                ("meter_reading", "recorded_at"): "CURRENT_TIMESTAMP(6)",
                ("payment", "posted_at"): "CURRENT_TIMESTAMP(6)", ("complaint", "opened_at"): "CURRENT_TIMESTAMP(6)"}
    binary = {("consumer", "consumer_ref"), ("consumer", "status"), ("meter", "meter_number"), ("meter", "status"),
              ("payment", "receipt_ref"), ("payment", "method"), ("complaint", "status")}
    for table, _, column, kind, is_nullable, default, _, collation in sections["COLUMN"]:
        key = (table, column)
        require(is_nullable == ("YES" if key in nullable else "NO"), f"Nullability mismatch: {key}")
        require(default == defaults.get(key, "NULL"), f"Default mismatch: {key} = {default}")
        expected = "utf8mb4_0900_bin" if key in binary else "utf8mb4_0900_ai_ci"
        require(collation == (expected if kind.startswith("varchar") else "NULL"), f"Collation mismatch: {key}")
    named = re.findall(r"CONSTRAINT (ck_\w+) CHECK", (MIGRATIONS / "001_initial_schema.sql").read_text())
    require({row[1] for row in sections["CHECK"]} == set(named)
            and all(row[2] == "YES" for row in sections["CHECK"]), "CHECKs differ from migration")
    require({r[0] for r in sections["ROUTINE"]} == ROUTINES
            and all(r[1] == "PROCEDURE" and r[5] != "NULL" for r in sections["ROUTINE"]), "Routine catalog mismatch")
    return [(tag, str(count)) for tag, count in (
        ("base_tables", len(sections["TABLE"])), ("columns", len(physical)), ("primary_keys", len(primary)),
        ("alternate_keys", len(ALT_KEYS)), ("candidate_keys", len(primary) + len(ALT_KEYS)),
        ("foreign_keys", len(fks)), ("checks", len(sections["CHECK"])), ("unique_indexes", len(unique)),
        ("all_indexes", len({entry[:2] for entry in sections["INDEX"]})), ("routines", len(sections["ROUTINE"])),
        ("triggers", 0),
    )]


def empty(owner):
    counts = owner.query(" UNION ALL ".join(f"SELECT COUNT(*) FROM {name}" for name in NAMES) + ";")
    require(counts.splitlines() == ["0"] * len(NAMES), f"R3 is only safe on an empty schema: {owner.schema}")


def verify_all(clients, output, environment):
    output.mkdir(parents=True, exist_ok=True)
    access = []
    for target in TARGETS:
        for runtime, client in zip((False, True), clients[target]):
            access.append([environment, target, "runtime" if runtime else "owner", *preflight(client, runtime)])
    (output / "R3_ACCESS.tsv").write_text(
        "environment\ttarget\ttier\tschema\taccount\tversion\tfk_checks\tunique_checks\tpartial_revokes\trole\t"
        "grant_pattern\tprivileges\tprotected_targets_and_errors\n"
        + "".join("\t".join(row) + "\n" for row in access)
    )

    test_owner, test_runtime = clients["test"]
    test_metadata, summary = install(test_owner, "test", output)
    empty(test_owner)
    with (output / "R3_CONSTRAINT_TEST_RESULTS.tsv").open("w") as evidence:
        print("case\tgroup\tresult\tobserved", file=evidence)
        run_cases(test_owner, test_runtime, evidence)
    empty(test_owner)

    dev_owner, dev_runtime = clients["dev"]
    dev_metadata, _ = install(dev_owner, "dev", output)
    require(test_metadata == dev_metadata, "Test and development metadata diverge")
    empty(dev_owner)
    for client in (dev_runtime, test_runtime):
        require(client.query("SELECT COUNT(*) FROM consumer;") == "0", "Runtime read smoke check")
    summary += [("metadata_sha256", sha256(test_metadata.encode()).hexdigest()),
                ("schema_metadata_parity", "PASS"), ("empty_test_and_dev", "PASS"), ("environment", environment)]
    (output / "R3_METADATA_SUMMARY.tsv").write_text("".join("\t".join(row) + "\n" for row in summary))
    print(f"R3: test passed before development migration, metadata identical, both schemas empty ({environment})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="directory for sanitized verification artifacts")
    parser.add_argument("--mysql", default="/opt/homebrew/opt/mysql@8.4/bin/mysql")
    args = parser.parse_args()
    clients = {}
    for target, (schema, owner, runtime) in TARGETS.items():
        clients[target] = [
            Client([args.mysql, "--no-defaults", f"--login-path=voltledger-v2-{target}{suffix}",
                    "--socket=/tmp/mysql.sock"], schema, account)
            for suffix, account in (("", owner), ("-run", runtime))
        ]
    verify_all(clients, args.output, "persistent local Homebrew server")


if __name__ == "__main__":
    main()
