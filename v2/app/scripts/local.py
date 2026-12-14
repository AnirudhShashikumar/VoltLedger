#!/usr/bin/env python3
"""Collect local runtime credentials privately, or launch with a validated local profile."""
import argparse
import getpass
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

APP = Path(__file__).resolve().parents[1]
UUID = "6cb297b6-f0e0-11f1-822f-5664f18ff82c"
PINNED_NODE = APP / "node_modules/.bin"
MYSQL = "/opt/homebrew/opt/mysql@8.4/bin/mysql"


def owner_check(path, kind):
    info = path.lstat()
    matches = stat.S_ISDIR(info.st_mode) if kind == "directory" else stat.S_ISREG(info.st_mode)
    if not matches or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise SystemExit(f"The private {kind} must be owned by you and inaccessible to other users.")


def verify_tools():
    if not shutil.which("node") or not shutil.which("npm"):
        raise SystemExit("Put Node.js 24.24.0 and npm 11.21.3 on PATH.")
    if not PINNED_NODE.is_dir():
        raise SystemExit("Install the pinned application dependencies with npm ci.")


def configured_schema(mode):
    return "voltledger_v2_app_" + ("dev" if mode == "development" else "test")


def configure(profile, mode):
    if not sys.stdin.isatty() or not sys.stderr.isatty():
        raise SystemExit("Run configure in an interactive local terminal.")
    if profile.exists() or profile.is_symlink():
        owner_check(profile, "file")
        if input("Replace the existing local credential profile? Type replace: ") != "replace":
            raise SystemExit("Credential profile kept.")
    data = {
        "admin": getpass.getpass("Local MySQL admin runtime password: "),
        "consumer": getpass.getpass("Local MySQL consumer runtime password: "),
    }
    if not all(value.strip() for value in data.values()):
        raise SystemExit("Both runtime passwords are required.")
    schema = configured_schema(mode)
    for role, password in data.items():
        account = schema + "_" + role
        result = subprocess.run(
            [MYSQL, "--no-defaults", "--no-login-paths", "--protocol=SOCKET", "--socket=/tmp/mysql.sock",
             "--user=" + account, "--database=" + schema, "--batch", "--skip-column-names",
             "--connect-timeout=3", "-e", "SELECT CURRENT_USER();"],
            env={**os.environ, "MYSQL_PWD": password}, capture_output=True, text=True, timeout=8,
        )
        if result.returncode != 0 or result.stdout.strip() != account + "@localhost":
            raise SystemExit(f"The local server rejected the {mode} {role} runtime authentication. Profile kept.")
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=profile.parent, delete=False) as handle:
            temp = Path(handle.name)
            json.dump(data, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, profile)
    finally:
        if temp and temp.exists():
            temp.unlink()
    print(f"Saved private {profile.name} with mode 0600.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("configure", "admin", "dev", "start", "e2e", "check"))
    parser.add_argument("mode", choices=("development", "test"))
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if args.port is not None and (args.operation not in {"dev", "start"} or not 1024 <= args.port <= 65535):
        parser.error("--port requires dev or start and an unprivileged port between 1024 and 65535")
    os.chdir(APP)
    local = APP / ".local"
    local.mkdir(mode=0o700, exist_ok=True)
    owner_check(local, "directory")
    profile = local / f"{args.mode}-database.json"
    if args.operation == "configure":
        configure(profile,args.mode)
        return
    verify_tools()
    if args.operation == "admin":
        if not sys.stdin.isatty() or not sys.stderr.isatty():
            raise SystemExit("Create the administrator from an interactive local terminal.")
        username = input("Local administrator username: ").strip()
        password = getpass.getpass("Set a new local application password: ")
        if len(password) < 12 or password != getpass.getpass("Repeat the new password: "):
            raise SystemExit("Use at least 12 characters and enter the same password twice.")
        subprocess.run(["node","--conditions=react-server","scripts/identity.ts","create-admin",username],
                       input=password, text=True, check=True,
                       env={**os.environ,"VOLTLEDGER_MODE":args.mode,"VOLTLEDGER_TEST_RUN":""})
        return
    if not profile.exists():
        raise SystemExit(f"Configure {args.mode} first using scripts/local.py.")
    owner_check(profile, "file")
    credentials = json.loads(profile.read_text())
    schema = configured_schema(args.mode)
    if args.operation == "e2e" and args.mode != "test":
        raise SystemExit("Browser integration tests require the isolated test target.")
    port = 4318 if args.operation == "e2e" else args.port or 3000
    environment = os.environ.copy()
    environment.update({
        "VOLTLEDGER_MODE":args.mode,
        "VOLTLEDGER_DB_ENABLED":"true",
        "VOLTLEDGER_DB_NAME":schema,
        "VOLTLEDGER_DB_USER":schema + "_admin",
        "VOLTLEDGER_DB_PASSWORD":credentials["admin"],
        "VOLTLEDGER_CONSUMER_DB_PASSWORD":credentials["consumer"],
        "VOLTLEDGER_DB_SERVER_UUID":UUID,
        "VOLTLEDGER_DB_SOCKET":"/tmp/mysql.sock",
        "VOLTLEDGER_ORIGIN":f"http://127.0.0.1:{port}",
        "VOLTLEDGER_DEMO_AS_OF":"2026-12-09" if args.snapshot else "",
        "NEXT_TELEMETRY_DISABLED":"1",
    })
    if args.operation == "check":
        environment["VOLTLEDGER_VERIFY_PROFILE"] = "1"
        environment["NODE_ENV"] = "production"
        os.execvpe("npm",["npm","run","test:profile"],environment)
    if args.operation == "e2e":
        if args.snapshot:
            raise SystemExit("Full browser mutations require the current local cutoff.")
        os.execvpe("npm",["npm","run","test:browser-db"],environment)
    if not (local / f"{args.mode}-identity.json").is_file():
        raise SystemExit("Create the first local administrator using scripts/identity.ts.")
    readiness = subprocess.run(
        ["npm","run","test:profile","--","-t","both runtime mysql2 identities"],
        env={**environment,"NODE_ENV":"production","VOLTLEDGER_VERIFY_PROFILE":"1"},
        capture_output=True, timeout=20,
    )
    if readiness.returncode:
        raise SystemExit("Both local runtime identities must authenticate. Check MySQL and the private profile.")
    print(f"VoltLedger {args.mode} can be opened at http://127.0.0.1:{port}",flush=True)
    os.execvpe("npm",["npm","run",args.operation,"--","--port",str(port)],environment)


if __name__ == "__main__":
    main()
