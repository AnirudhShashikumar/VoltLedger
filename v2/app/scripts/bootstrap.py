"""Install the certified payload and app routines using existing scoped login paths."""
import argparse
import re
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V2 / "database/verification"))
from verify_assessed_queries import load_approved_baseline, snapshot
from verify_r3 import Client, inventory, metadata, ROUTINES, require

MYSQL = "/opt/homebrew/opt/mysql@8.4/bin/mysql"
SCOPES = {"dev": "voltledger_v2_app_dev", "test": "voltledger_v2_app_test"}
ADDITIONS = {"app_create_consumer", "app_update_consumer", "app_delete_consumer",
             "app_register_meter", "app_retire_meter"}
ADMIN_CALLS = ADDITIONS | {"record_reading", "publish_tariff", "issue_bill", "post_payment", "transition_complaint"}
SERVER = "6cb297b6-f0e0-11f1-822f-5664f18ff82c"
INSTALL = {"SELECT", "INSERT", "UPDATE", "CREATE", "REFERENCES",
           "CREATE ROUTINE", "EXECUTE", "DELETE"}


def checked_client(mode, role, require_runtime_calls=False):
    schema = SCOPES[mode]
    account = f"{schema}_{role}"
    client = Client([MYSQL, "--no-defaults", f"--login-path=voltledger-app-{mode}-{role}",
                     f"--user={account}", "--socket=/tmp/mysql.sock"], schema, account)
    actual = client.query("SELECT DATABASE(),CURRENT_USER(),VERSION(),@@server_uuid,@@socket,"
                          "@@partial_revokes,CURRENT_ROLE(),@@foreign_key_checks,@@unique_checks;").split("\t")
    require(actual == [schema, account + "@localhost", "8.4.13", SERVER, "/tmp/mysql.sock",
                       "0", "NONE", "1", "1"], "Unexpected identity, server, or session")
    require(set(client.query("SHOW DATABASES;").splitlines()) <=
            {schema, "information_schema", "performance_schema"}, "Unexpected schema visibility")
    pattern = schema.replace("_", "\\_")
    scope = False
    calls = set()
    for grant in client.query("SHOW GRANTS;").splitlines():
        suffix = f" TO `{account}`@`localhost`"
        require(grant.endswith(suffix), "Unexpected grant recipient")
        body = grant[:-len(suffix)]
        if body == "GRANT USAGE ON *.*":
            continue
        scope_suffix = f" ON `{pattern}`.*"
        if body.endswith(scope_suffix):
            permissions = set(body[6:-len(scope_suffix)].split(", "))
            allowed = (INSTALL, INSTALL - {"DELETE"}) if role == "install" else ({"SELECT"},)
            require(not scope and permissions in allowed, "Unexpected schema grants")
            if role == "install":
                client.can_delete = "DELETE" in permissions
            scope = True
            continue
        match = re.fullmatch(r"GRANT (.+) ON PROCEDURE `(\w+)`\.`(\w+)`", body)
        privileges = {"EXECUTE", "ALTER ROUTINE"} if role == "install" else {"EXECUTE"}
        allowed_routines = {"install": ROUTINES | ADDITIONS, "admin": ADMIN_CALLS, "consumer": {"file_complaint"}}[role]
        require(match is not None and match[2] == schema and match[3] in allowed_routines
                and set(match[1].split(", ")) <= privileges, "Unexpected routine grant")
        calls.add(match[3])
    require(scope, "Missing exact schema-level grant")
    if require_runtime_calls and role != "install":
        expected = ADMIN_CALLS if role == "admin" else {"file_complaint"}
        require(calls == expected, f"Missing exact runtime routine grants for {account}")
    return client


def certified_catalog(owner):
    actual = metadata(owner)
    rows = actual.splitlines(keepends=True)
    core = "".join(row for row in rows if not (
        row.startswith("ROUTINE\t") and row.split("\t")[1] in ADDITIONS
    ))
    baseline = (V2 / "docs/evidence/R9_REPLAY_METADATA.tsv").read_text()
    require(core == baseline, "Catalog differs from the certified V2 model")
    return core


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=SCOPES)
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--runtime-grants", action="store_true")
    args = parser.parse_args()
    owner = checked_client(args.mode, "install")
    readers = [checked_client(args.mode, role, args.runtime_grants) for role in ("admin", "consumer")]
    if args.install:
        require(inventory(owner) == (0, 0, 0), "Bootstrap requires an empty target")
        require(getattr(owner, "can_delete", False), "App delete definer needs scoped DELETE")
        allow = f"DATABASE() = '{owner.schema}' AND CURRENT_USER() = '{owner.account}@localhost'"
        for name in ("001_initial_schema.sql", "002_guarded_operations.sql"):
            sql = (V2 / "database/migrations" / name).read_text()
            original = "DATABASE() IN ('voltledger_v2_test', 'voltledger_v2')"
            require(sql.count(original) == 1, "Unexpected migration launch guard")
            owner.query(sql.replace(original, allow, 1))
        seed = (V2 / "database/seeds/001_demo_data.sql").read_text()
        original = "REGEXP_LIKE(DATABASE(), '^voltledger_v2(_(test|replay))?$', 'c')"
        require(seed.count(original) == 1, "Unexpected seed launch guard")
        owner.query(seed.replace(original, allow, 1))
        owner.query((V2 / "app/database/001_app_operations.sql").read_text())
    core = certified_catalog(owner)
    routines = set(owner.query("SELECT ROUTINE_NAME FROM information_schema.ROUTINES "
                               "WHERE ROUTINE_SCHEMA=DATABASE()").splitlines())
    require(routines == ROUTINES | ADDITIONS, "Application routine inventory differs")
    baseline = load_approved_baseline()
    for reader in readers:
        _, records, digest = snapshot(reader, core, reader.schema, baseline)
        print(f"{reader.schema} {reader.account}: 7 tables, 42 columns, "
              f"{sum(row[1] for row in records)} canonical rows, SHA-256 {digest}")
    print("Independent Decimal reconciliation: " + "; ".join(
        f"{metric}={baseline[2][metric]}" for metric in (
            "consumption_kwh", "billed_inr", "paid_inr", "outstanding_inr", "collection_efficiency_pct")))


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError) as error:
        raise SystemExit(str(error))
