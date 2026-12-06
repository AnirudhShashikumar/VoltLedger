#!/usr/bin/env python3
"""Reconcile captured MySQL TSV metadata with the approved VoltLedger registers."""

import argparse
from collections import defaultdict
from pathlib import Path
import re
import runpy


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/database"
REGISTERS = runpy.run_path(str(DOCS / "diagrams/render_relational.py"))
DICTIONARY = REGISTERS["read_dictionary"]()
MIGRATION = ROOT / "database/migrations/001_initial_schema.sql"
NULL = "NULL"
COLLATION = "utf8mb4_0900_ai_ci"


def require(actual, expected, context):
    if actual != expected:
        raise ValueError(f"{context}: expected {expected!r}, observed {actual!r}")


def read_snapshot(path):
    records = defaultdict(list)
    for line in path.read_text().splitlines():
        tag, *fields = line.split("\t")
        records[tag].append(tuple(fields))
    require(set(records), {"TABLE", "COLUMN", "FK", "CHECK", "INDEX"}, "metadata sections")
    return records


def planned_foreign_keys():
    pattern = r"^\| F\d+ \| (\w+) \| (\w+)\.(\w+) \| (\w+)\.(\w+) \|"
    return {(child, name, field, parent, pk, "1", "NO ACTION", "NO ACTION")
            for name, child, field, parent, pk in re.findall(
                pattern, (DOCS / "REFERENTIAL_ACTIONS.md").read_text(), re.M)}


def planned_keys():
    keys = defaultdict(dict)
    pattern = r"^\| (\w+) \| (.+?) \| (.+?) \| (.+?) \|$"
    for table, primary, ordinary, scoped in re.findall(pattern, (DOCS / "KEYS_AND_CONSTRAINTS.md").read_text(), re.M):
        if table not in DICTIONARY:
            continue
        keys[table]["PRIMARY"] = tuple(primary.strip("()").split(", "))
        for name, fields in re.findall(r"(uq_\w+) \(([^)]+)\)", ordinary):
            logical_names = {column[0] for column in DICTIONARY[table]}
            keys[table][name] = tuple(field for field in fields.split(", ") if field in logical_names)
        for name in re.findall(r"uq_\w+", scoped):
            keys[table][name] = (NULL,)
    return keys


def planned_physical_parts():
    checks, indexes, expressions = {}, {}, {}
    blocks = re.split(r"CREATE TABLE (\w+) \(", MIGRATION.read_text())
    for table, body in zip(blocks[1::2], blocks[2::2]):
        checks[table] = set(re.findall(r"CONSTRAINT (ck_\w+) CHECK", body))
        indexes[table] = {name: tuple(parts.split(", "))
                          for name, parts in re.findall(r"^    KEY (ix_\w+) \(([^)]+)\)", body, re.M)}
        expressions[table] = {name: expression for name, expression in re.findall(
            r"UNIQUE KEY (uq_\w+) \(\(([^\n]+)\)\),", body)}
    return checks, indexes, expressions


def expected_column(table, ordinal, column):
    name, approved_type, nullable_default, _ = column
    nullable, default = nullable_default.split("/", 1)
    type_name = {"ID": "bigint unsigned"}.get(approved_type, approved_type.removesuffix(" UTC").removesuffix(" B").lower())
    collation = NULL
    if approved_type.startswith("VARCHAR"):
        collation = "utf8mb4_0900_bin" if approved_type.endswith(" B") else COLLATION
    return (table, str(ordinal), name, type_name, "YES" if nullable == "N" else "NO",
            NULL if default in ("—", "NULL", "generated") else default,
            "auto_increment" if default == "generated" else "", collation)


def sql_expression(value):
    value = value.replace("\\'", "'").replace("_utf8mb4'", "'")
    parts = re.split(r"('[^']*')", value)
    normalized = "".join(part if index % 2 else re.sub(r"[\s`]", "", part).lower()
                         for index, part in enumerate(parts))
    return re.sub(r"^if\(\(([^()]+)\),", r"if(\1,", normalized)


def verify(records):
    tables = set(DICTIONARY)
    require(set(records["TABLE"]), {(table, "InnoDB", COLLATION) for table in tables}, "tables / engine / collation")
    columns = {expected_column(table, ordinal, column)
               for table, columns in DICTIONARY.items() for ordinal, column in enumerate(columns, 1)}
    require(set(records["COLUMN"]), columns, "column definitions, nullability, defaults and collation")
    foreign_keys = planned_foreign_keys()
    require(set(records["FK"]), foreign_keys, "named FK paths and actions")

    checks, support_indexes, expressions = planned_physical_parts()
    passed_checks = defaultdict(set)
    for table, name, enforced, clause in records["CHECK"]:
        require(enforced, "YES", f"CHECK enforcement {name}")
        require(bool(clause), True, f"CHECK clause {name}")
        passed_checks[table].add(name)
    require(dict(passed_checks), checks, "named checks")

    unique = defaultdict(dict)
    support = defaultdict(dict)
    functional = defaultdict(dict)
    for table, name, non_unique, seq, column, expression, prefix, visible, index_type in records["INDEX"]:
        require((prefix, visible, index_type), (NULL, "YES", "BTREE"), f"index characteristics {name}")
        group = unique if non_unique == "0" else support
        fields = group[table].setdefault(name, [])
        require(len(fields) + 1, int(seq), f"index column order {name}")
        fields.append(column)
        if expression != NULL:
            require(column, NULL, f"functional index {name}")
            functional[table][name] = sql_expression(expression)

    approved_keys = planned_keys()
    for table in sorted(tables):
        require({name: tuple(fields) for name, fields in unique[table].items()}, approved_keys[table],
                f"primary, alternate and conditional keys on {table}")
        require({name: tuple(fields) for name, fields in support[table].items()}, support_indexes[table],
                f"named FK support indexes on {table}")
        require(functional[table], {name: sql_expression(expr) for name, expr in expressions[table].items()},
                f"scoped index expressions on {table}")

    for table, name, column, *_ in foreign_keys:
        require(any(parts[0] == column for parts in list(unique[table].values()) + list(support[table].values())),
                True, f"first-column FK index coverage for {name}")

    print("Relation\tColumns\tPK\tAK\tFK\tCHECK\tScoped unique\tSupport indexes")
    alternates = REGISTERS["read_alternate_keys"]()
    for table in DICTIONARY:
        print(table, len(DICTIONARY[table]), 1, len(alternates[table]),
              sum(key[0] == table for key in foreign_keys), len(checks[table]),
              len(unique[table]) - 1 - len(alternates[table]), len(support[table]), sep="\t")
    print("Total", len(columns), len(tables), sum(map(len, alternates.values())), len(foreign_keys),
          len(records["CHECK"]), sum(len(unique[table]) - 1 - len(alternates[table]) for table in tables),
          sum(map(len, support.values())), sep="\t")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test_snapshot", type=Path)
    parser.add_argument("development_snapshot", type=Path, nargs="?")
    args = parser.parse_args()
    test = read_snapshot(args.test_snapshot)
    verify(test)
    if args.development_snapshot:
        require(read_snapshot(args.development_snapshot), test, "development matches tested metadata")
        print("Development schema metadata matches test.")


if __name__ == "__main__":
    main()
