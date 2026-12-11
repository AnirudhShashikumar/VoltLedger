#!/usr/bin/env python3
"""Compare V1 package files and read-only live snapshots with the D9 baseline."""

import csv
from hashlib import sha256
from pathlib import Path
import runpy
import subprocess
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "docs/evidence/database"
MYSQL = "/opt/homebrew/opt/mysql@8.4/bin/mysql"
ZIP_SHA256 = "267aa4763f8937bda5c520d4dc93fdbf9af63c8d1b814e1ca6b10d91f7b94bc0"
TARGETS = (
    ("voltledger-d2-dev", "voltledger", "anirudh@localhost"),
    ("voltledger-d2-test", "voltledger_test", "voltledger_test@localhost"),
    ("voltledger-d9-replay", "voltledger_replay", "voltledger_replay@localhost"),
)


def verify_files():
    team = "T05_Electricity Bill Management System"
    staging = ROOT / "submission-staging"
    inventory = EVIDENCE / "D9_FINAL_ARTIFACT_INVENTORY.tsv"
    preserved_paths = ("database", "docs/database", "docs/evidence", "docs/academic", "docs/references")
    subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", *preserved_paths], cwd=ROOT, check=True)
    committed = subprocess.check_output(["git", "ls-tree", "--name-only", "HEAD:submission-staging"],
                                        cwd=ROOT, text=True).splitlines()
    committed_team = team if team in committed else "TXX_Electricity Bill Management System"
    archive_path = staging / (team + ".zip")
    if sha256(archive_path.read_bytes()).hexdigest() != ZIP_SHA256:
        raise ValueError("Original ZIP differs from the R0 fingerprint")
    with inventory.open() as source, ZipFile(archive_path) as archive:
        rows = list(csv.DictReader(source, delimiter="\t"))
        if len(rows) != 16 or archive.testzip() is not None:
            raise ValueError("Original package inventory or ZIP does not reconcile")
        for row in rows:
            name = row["relative_filename"]
            git_path = f"submission-staging/{committed_team}/{name}"
            original = subprocess.check_output(["git", "show", f"HEAD:{git_path}"], cwd=ROOT)
            current = (staging / team / name).read_bytes()
            archived = archive.read(f"{team}/{name}")
            if original != current or current != archived or sha256(current).hexdigest() != row["sha256"]:
                raise ValueError(f"V1 artifact mismatch: {name}")
    print("V1_STAGING\t16\tPASS")


def verify_live():
    seed = runpy.run_path(str(ROOT / "database/verification/verify_seed_data.py"))
    fixture = {}
    for line in (EVIDENCE / "D9_REPLAY_FIXTURE.tsv").read_text().splitlines():
        fields = line.split("\t")
        if fields[0] == "TABLE":
            fixture[fields[1]] = (int(fields[2]), fields[3])
    for login, schema, account in TARGETS:
        session = "SELECT DATABASE(), CURRENT_USER();\n"
        schema_sql = (ROOT / "database/verification/verify_schema.sql").read_text()
        query = (
            session + "SET SESSION time_zone = '+00:00';\n"
            "START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;\n"
            + schema_sql + "\n" + seed["snapshot_queries"]() + "\nROLLBACK;"
        )
        command = [MYSQL, "--no-defaults", f"--login-path={login}", "--protocol=SOCKET",
                   "--socket=/tmp/mysql.sock", f"--database={schema}", "--default-character-set=utf8mb4",
                   "--batch", "--raw", "--skip-column-names", "--skip-reconnect", "--skip-force"]
        result = subprocess.run(command, input=query, capture_output=True, text=True, timeout=25)
        if result.returncode:
            raise RuntimeError(f"Could not verify {schema}: {result.stderr.strip()}")
        identity, *lines = result.stdout.splitlines()
        if identity != f"{schema}\t{account}":
            raise ValueError(f"Unexpected V1 identity for {schema}")
        hashed = {table: sha256() for table in fixture}
        counts = dict.fromkeys(fixture, 0)
        metadata = []
        for line in lines:
            label, value = line.split("\t", 1)
            if label in fixture:
                hashed[label].update((value + "\n").encode())
                counts[label] += 1
            else:
                metadata.append(line)
        for table, (count, digest) in fixture.items():
            if (counts[table], hashed[table].hexdigest()) != (count, digest):
                raise ValueError(f"V1 fixture differs from D9 for {schema}.{table}")
        actual = "\n".join(metadata) + "\n"
        if actual != (EVIDENCE / "D2_SCHEMA_METADATA.tsv").read_text():
            raise ValueError(f"V1 metadata differs from D2 for {schema}")
        print(f"{schema}\t{len(fixture)}\t{sum(counts.values())}\t"
              f"{sha256(actual.encode()).hexdigest()}\tPASS")


if __name__ == "__main__":
    verify_files()
    verify_live()
