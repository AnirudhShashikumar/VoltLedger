#!/usr/bin/env python3
"""Run the production R3 suite on a fresh, socket-only Homebrew MySQL instance."""

import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import time

from verify_r3 import Client, TARGETS, verify_all


def provision(mysql, folder, socket):
    # This bootstrap account belongs only to the private instance. Root does no migration or tests.
    admin = [mysql, "--no-defaults", "--no-login-paths", "--user=root", "--protocol=SOCKET",
             f"--socket={socket}", "--batch", "--raw", "--skip-column-names"]

    def bootstrap(sql):
        result = subprocess.run(admin, input=sql, text=True, capture_output=True, timeout=8)
        if result.returncode:
            # Do not include a CREATE USER result or generated password in diagnostics.
            error = re.search(r"ERROR \d+", result.stderr)
            raise RuntimeError(f"Private MySQL bootstrap failed ({error[0] if error else 'connection'})")
        return result.stdout

    clients = {}
    for target, (schema, owner, runtime) in TARGETS.items():
        bootstrap(f"CREATE DATABASE {schema} CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;")
        scope = schema.replace("_", "\\_")
        clients[target] = []
        for account, permissions in (
            (owner, "SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES, CREATE ROUTINE, EXECUTE"),
            (runtime, "SELECT, EXECUTE"),
        ):
            row = bootstrap(f"CREATE USER '{account}'@'localhost' IDENTIFIED BY RANDOM PASSWORD;")
            password = row.strip("\n").split("\t")[2]
            # Encode a generated password as a quoted option-file value.
            encoded = password.replace("\\", "\\\\").replace('"', '\\"')
            options = folder / (account + ".cnf")
            options.touch(mode=0o600)
            options.write_text(f'[client]\nuser={account}\npassword="{encoded}"\nsocket={socket}\n')
            bootstrap(f"GRANT {permissions} ON `{scope}`.* TO '{account}'@'localhost';")
            clients[target].append(Client([mysql, f"--defaults-file={options}", "--no-login-paths"], schema, account))
    bootstrap("ALTER USER 'root'@'localhost' ACCOUNT LOCK;")
    return clients


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mysql-base", type=Path, default=Path("/opt/homebrew/opt/mysql@8.4"))
    args = parser.parse_args()
    base = args.mysql_base.resolve(strict=True)
    mysql = str(base / "bin/mysql")
    with TemporaryDirectory(prefix="vl3-", dir="/private/tmp") as scratch:
        folder = Path(scratch)
        data = folder / "data"
        data.mkdir()
        socket = folder / "db.sock"
        log = folder / "server.log"
        options = [
            str(base / "bin/mysqld"), "--no-defaults", f"--basedir={base}", f"--datadir={data}",
            f"--tmpdir={folder}", f"--log-error={log}", "--skip-networking", "--mysqlx=OFF",
            "--skip-log-bin", "--innodb-buffer-pool-size=64M", "--innodb-redo-log-capacity=64M",
            "--secure-file-priv=NULL", "--partial-revokes=OFF",
        ]
        initialized = subprocess.run([*options, "--initialize-insecure"], capture_output=True, timeout=45)
        if initialized.returncode:
            raise RuntimeError("Private MySQL initialization failed: " + log.read_text()[-2000:])
        server = subprocess.Popen(
            [*options, f"--socket={socket}", f"--pid-file={folder/'server.pid'}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            for _ in range(75):
                if server.poll() is not None:
                    raise RuntimeError("Private MySQL startup failed: " + log.read_text()[-2000:])
                if socket.exists():
                    if subprocess.run(
                        [str(base / "bin/mysqladmin"), "--no-defaults", "--no-login-paths", "--user=root",
                         "--protocol=SOCKET", f"--socket={socket}", "ping"],
                        capture_output=True, timeout=3,
                    ).returncode == 0:
                        break
                time.sleep(0.2)
            else:
                raise RuntimeError("Private MySQL did not accept socket connections")
            verify_all(provision(mysql, folder, socket), args.output, "disposable socket-only Homebrew instance")
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()


if __name__ == "__main__":
    main()
