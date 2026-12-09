#!/usr/bin/env python3
"""Run focused V2 SQL probes on a fresh, socket-only MySQL 8.4 instance."""

import argparse
from pathlib import Path
import re
import secrets
import subprocess
from tempfile import TemporaryDirectory
import time


SCHEMA = "voltledgerv2probe"
ACCOUNT = "voltledger_probe"

# These are test projections. They do not create the finalized R3 schema.
SETUP = """
SET SESSION time_zone = '+00:00';
CREATE TABLE consumer (consumer_id INT UNSIGNED PRIMARY KEY) ENGINE=InnoDB;
CREATE TABLE meter (
    meter_id INT UNSIGNED PRIMARY KEY,
    consumer_id INT UNSIGNED NOT NULL,
    FOREIGN KEY (consumer_id) REFERENCES consumer(consumer_id)
) ENGINE=InnoDB;
CREATE TABLE meter_reading (
    meter_id INT UNSIGNED NOT NULL,
    reading_month DATE NOT NULL,
    cumulative_kwh DECIMAL(12,3) NOT NULL CHECK(cumulative_kwh >= 0),
    recorded_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (meter_id, reading_month),
    FOREIGN KEY (meter_id) REFERENCES meter(meter_id),
    CHECK (DAYOFMONTH(reading_month) = 1)
) ENGINE=InnoDB;
CREATE TABLE bill (
    bill_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    meter_id INT UNSIGNED NOT NULL,
    opening_month DATE NOT NULL,
    closing_month DATE GENERATED ALWAYS AS
        (DATE_ADD(opening_month, INTERVAL 1 MONTH)) STORED NOT NULL,
    issued_on DATE NOT NULL,
    due_on DATE NOT NULL,
    posted_amount_inr DECIMAL(16,2) NOT NULL CHECK (posted_amount_inr >= 0),
    CHECK (due_on > issued_on),
    UNIQUE KEY ak_bill_opening (meter_id, opening_month),
    UNIQUE KEY ak_bill_closing (meter_id, closing_month),
    CONSTRAINT fk_bill_meter FOREIGN KEY (meter_id) REFERENCES meter(meter_id),
    CONSTRAINT fk_bill_opening FOREIGN KEY (meter_id, opening_month)
        REFERENCES meter_reading(meter_id, reading_month),
    CONSTRAINT fk_bill_closing FOREIGN KEY (meter_id, closing_month)
        REFERENCES meter_reading(meter_id, reading_month)
) ENGINE=InnoDB;
CREATE TABLE tariff (
    tariff_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    effective_month DATE NOT NULL CHECK (DAYOFMONTH(effective_month) = 1),
    lower_kwh DECIMAL(12,3) NOT NULL CHECK (lower_kwh >= 0),
    rate_inr_per_kwh DECIMAL(8,4) NOT NULL CHECK (rate_inr_per_kwh > 0),
    UNIQUE KEY ak_tariff_breakpoint (effective_month, lower_kwh)
) ENGINE=InnoDB;
CREATE TABLE complaint (
    complaint_id INT UNSIGNED PRIMARY KEY,
    general_consumer_id INT UNSIGNED,
    bill_id INT UNSIGNED,
    FOREIGN KEY (general_consumer_id) REFERENCES consumer(consumer_id),
    FOREIGN KEY (bill_id) REFERENCES bill(bill_id),
    CHECK ((general_consumer_id IS NOT NULL) <> (bill_id IS NOT NULL))
) ENGINE=InnoDB;
CREATE TABLE payment (
    payment_id INT UNSIGNED PRIMARY KEY,
    bill_id INT UNSIGNED NOT NULL,
    receipt_ref VARCHAR(32) NOT NULL UNIQUE,
    amount_inr DECIMAL(16,2) NOT NULL CHECK (amount_inr > 0),
    FOREIGN KEY (bill_id) REFERENCES bill(bill_id)
) ENGINE=InnoDB;

INSERT INTO consumer VALUES (1), (2);
INSERT INTO meter VALUES (1, 1), (2, 2), (3, 1);
INSERT INTO meter_reading (meter_id, reading_month, cumulative_kwh) VALUES
    (1,'2026-10-01',1250), (1,'2026-11-01',1600), (1,'2026-12-01',1600),
    (2,'2026-10-01',20), (3,'2026-11-01',2100),
    (3,'2026-12-01',2200), (3,'2027-01-01',2225);
INSERT INTO tariff (effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    ('2026-10-01',0,3), ('2026-10-01',100,4.5),
    ('2026-10-01',200,6), ('2026-10-01',300,7.5),
    ('2026-11-01',0,4), ('2026-11-01',100,6);
"""

BILL = "INSERT INTO bill (meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES "
SCHEDULE = """
SELECT b.opening_month, (
    SELECT MAX(t.effective_month) FROM tariff AS t WHERE t.effective_month <= b.opening_month
) FROM bill AS b WHERE b.meter_id=1 ORDER BY b.opening_month;
"""
PRICE = """
WITH usage_cases AS (
    SELECT CAST(0 AS DECIMAL(12,3)) AS units
    UNION ALL SELECT 0.005 UNION ALL SELECT 100.000
    UNION ALL SELECT 200.000 UNION ALL SELECT 300.000 UNION ALL SELECT 350.000
), bands AS (
    SELECT lower_kwh, LEAD(lower_kwh) OVER (ORDER BY lower_kwh) AS upper_kwh,
           rate_inr_per_kwh
    FROM tariff WHERE effective_month='2026-10-01'
)
SELECT units, SUM(ROUND(
    GREATEST(0.000, LEAST(units, COALESCE(upper_kwh, units)) - lower_kwh)
    * rate_inr_per_kwh, 2
)) AS posted_amount
FROM usage_cases CROSS JOIN bands GROUP BY units ORDER BY units;
"""


def run_probes(client):
    def execute(statement):
        return subprocess.run(
            client, input=statement, capture_output=True, text=True, timeout=12, check=False,
        )

    def check(name, statement, expected=""):
        result = execute(statement)
        if type(expected) is int:
            error = re.search(r"^ERROR\s+(\d+)", result.stderr)
            assert result.returncode != 0 and error and int(error[1]) == expected, (
                name, result.stdout, result.stderr,
            )
            value = f"MySQL rejected as expected ({expected})"
        else:
            assert result.returncode == 0 and result.stdout.strip() == expected, (
                name, result.stdout, result.stderr,
            )
            value = expected.replace("\n", " | ") or "accepted"
        print(f"{name}\tPASS\t{value}", flush=True)

    server = execute("""SELECT VERSION(), DATABASE(), CURRENT_USER(), @@skip_networking,
        @@foreign_key_checks, @@unique_checks, @@default_storage_engine,
        FIND_IN_SET('STRICT_TRANS_TABLES', @@sql_mode) > 0, FIND_IN_SET('ONLY_FULL_GROUP_BY', @@sql_mode) > 0;""")
    assert server.returncode == 0 and re.fullmatch(
        r"8\.4\.\d+[^\t]*\tvoltledgerv2probe\tvoltledger_probe@localhost\t1\t1\t1\tInnoDB\t1\t1",
        server.stdout.strip(),
    ), server
    print(f"server (version, schema, account, socket only, FK checks, unique checks, engine, strict, full GROUP BY)\t{server.stdout.strip()}")
    check("DDL probes", SETUP)
    check("stored nonnullable generated column",
          """SELECT CONCAT(DATA_TYPE, ':', IS_NULLABLE, ':', EXTRA), GENERATION_EXPRESSION
             FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE()
             AND TABLE_NAME='bill' AND COLUMN_NAME='closing_month';""",
          "date:NO:STORED GENERATED\t(`opening_month` + interval 1 month)")
    check("PK and required bill FK index prefixes",
          """SELECT TABLE_NAME, INDEX_NAME, NON_UNIQUE, GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX)
             FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE()
             AND TABLE_NAME IN ('meter_reading', 'bill')
             GROUP BY TABLE_NAME, INDEX_NAME, NON_UNIQUE ORDER BY TABLE_NAME, INDEX_NAME;""",
          "bill\tak_bill_closing\t0\tmeter_id,closing_month\n"
          "bill\tak_bill_opening\t0\tmeter_id,opening_month\n"
          "bill\tPRIMARY\t0\tbill_id\nmeter_reading\tPRIMARY\t0\tmeter_id,reading_month")
    check("bill referential actions",
          """SELECT CONSTRAINT_NAME, UPDATE_RULE, DELETE_RULE FROM information_schema.REFERENTIAL_CONSTRAINTS
             WHERE CONSTRAINT_SCHEMA=DATABASE() AND TABLE_NAME='bill' ORDER BY CONSTRAINT_NAME;""",
          "fk_bill_closing\tNO ACTION\tNO ACTION\nfk_bill_meter\tNO ACTION\tNO ACTION\n"
          "fk_bill_opening\tNO ACTION\tNO ACTION")
    check("first eligible boundary after mid-month installation",
          """SELECT DATE_ADD(LAST_DAY('2026-09-18'), INTERVAL 1 DAY),
             IF(DAYOFMONTH('2026-10-01')=1, DATE('2026-10-01'),
             DATE_ADD(LAST_DAY('2026-10-01'), INTERVAL 1 DAY));""",
          "2026-10-01\t2026-10-01")
    check("non-boundary observation rejected",
          "INSERT INTO meter_reading (meter_id,reading_month,cumulative_kwh) VALUES (1,'2026-10-02',1300);", 3819)
    check("duplicate reading key rejected",
          "INSERT INTO meter_reading (meter_id,reading_month,cumulative_kwh) VALUES (1,'2026-10-01',1250);", 1062)
    check("valid bill plus shared boundary and year rollover",
          BILL + "(1,'2026-10-01','2026-11-02','2026-11-17',1725),"
          "(1,'2026-11-01','2026-12-01','2026-12-16',0),"
          "(3,'2026-12-01','2027-01-02','2027-01-17',100);"
          "SELECT meter_id, opening_month, closing_month FROM bill ORDER BY bill_id;",
          "1\t2026-10-01\t2026-11-01\n1\t2026-11-01\t2026-12-01\n3\t2026-12-01\t2027-01-01")
    check("both reading FKs resolve the billed meter",
          """SELECT b.meter_id, o.meter_id, c.meter_id, c.cumulative_kwh-o.cumulative_kwh
             FROM bill b JOIN meter_reading o ON (o.meter_id,o.reading_month)=(b.meter_id,b.opening_month)
             JOIN meter_reading c ON (c.meter_id,c.reading_month)=(b.meter_id,b.closing_month)
             ORDER BY b.bill_id;""",
          "1\t1\t1\t350.000\n1\t1\t1\t0.000\n3\t3\t3\t25.000")
    check("missing opening, even with other meter's reading",
          BILL + "(3,'2026-10-01','2026-11-02','2026-11-17',1);", 1452)
    check("missing closing, even with other meter's reading",
          BILL + "(2,'2026-10-01','2026-11-02','2026-11-17',1);", 1452)
    check("duplicate meter-month rejected",
          BILL + "(1,'2026-10-01','2026-11-02','2026-11-17',1);", 1062)
    check("explicit override of generated date rejected",
          """INSERT INTO bill (meter_id,opening_month,closing_month,issued_on,due_on,posted_amount_inr)
             VALUES (1,'2026-10-01','2026-12-01','2026-12-02','2026-12-17',1);""", 3105)
    check("opening deletion restricted",
          "DELETE FROM meter_reading WHERE meter_id=1 AND reading_month='2026-10-01';", 1451)
    check("closing deletion restricted",
          "DELETE FROM meter_reading WHERE meter_id=1 AND reading_month='2026-12-01';", 1451)
    check("closing key update restricted",
          """UPDATE meter_reading SET reading_month='2027-01-01'
             WHERE meter_id=1 AND reading_month='2026-12-01';""", 1451)
    check("duplicate tariff breakpoint rejected",
          "INSERT INTO tariff (effective_month,lower_kwh,rate_inr_per_kwh) VALUES ('2026-10-01',100,9);", 1062)
    check("negative tariff breakpoint rejected",
          "INSERT INTO tariff (effective_month,lower_kwh,rate_inr_per_kwh) VALUES ('2026-10-01',-1,9);", 3819)
    check("derived contiguous tariff ends and final infinity",
          """SELECT lower_kwh, LEAD(lower_kwh) OVER (ORDER BY lower_kwh)
             FROM tariff WHERE effective_month='2026-10-01' ORDER BY lower_kwh;""",
          "0.000\t100.000\n100.000\t200.000\n200.000\t300.000\n300.000\tNULL")
    check("DECIMAL pricing including 350 kWh, zero, boundaries and half-paise", PRICE,
          "0.000\t0.00\n0.005\t0.02\n100.000\t300.00\n200.000\t750.00\n"
          "300.000\t1350.00\n350.000\t1725.00")
    check("round each slab before summing",
          "SELECT ROUND(0.005*1.0000,2)+ROUND(0.004*1.2500,2), ROUND(0.005*1.0000+0.004*1.2500,2);",
          "0.02\t0.01")
    check("schedule selected by opening month", SCHEDULE,
          "2026-10-01\t2026-10-01\n2026-11-01\t2026-11-01")
    check("publication cutoff rejects dates already billed, permits later append",
          """SELECT dates.effective_month, dates.effective_month >
             GREATEST((SELECT MAX(opening_month) FROM bill), (SELECT MAX(effective_month) FROM tariff))
             FROM (SELECT DATE('2026-10-01') AS effective_month
             UNION ALL SELECT DATE('2026-12-01') UNION ALL SELECT DATE('2027-01-01')) AS dates
             ORDER BY dates.effective_month;""", "2026-10-01\t0\n2026-12-01\t0\n2027-01-01\t1")
    check("later complete schedule leaves earlier selection unchanged",
          """INSERT INTO tariff (effective_month, lower_kwh, rate_inr_per_kwh) VALUES
             ('2027-01-01',0,5), ('2027-01-01',100,7);""" + SCHEDULE,
          "2026-10-01\t2026-10-01\n2026-11-01\t2026-11-01")
    check("direct and bill-linked complaint ownership",
          """INSERT INTO complaint VALUES (1,2,NULL),(2,NULL,1);
             SELECT q.complaint_id, COALESCE(q.general_consumer_id,m.consumer_id)
             FROM complaint q LEFT JOIN bill b ON b.bill_id=q.bill_id
             LEFT JOIN meter m ON m.meter_id=b.meter_id ORDER BY q.complaint_id;""", "1\t2\n2\t1")
    check("complaint missing both contexts", "INSERT INTO complaint VALUES (3,NULL,NULL);", 3819)
    check("complaint with both contexts", "INSERT INTO complaint VALUES (3,1,1);", 3819)
    check("complaint with nonexistent contextual bill", "INSERT INTO complaint VALUES (3,NULL,999);", 1452)
    check("partial payment, derived balance and state",
          """INSERT INTO payment VALUES (1,1,'R-1',600);
             SELECT b.posted_amount_inr-SUM(p.amount_inr),
                    IF(b.posted_amount_inr=SUM(p.amount_inr),'PAID','PARTIALLY_PAID')
             FROM bill b JOIN payment p ON p.bill_id=b.bill_id WHERE b.bill_id=1 GROUP BY b.bill_id;""",
          "1125.00\tPARTIALLY_PAID")
    check("zero payment rejected", "INSERT INTO payment VALUES (2,1,'R-2',0);", 3819)
    check("duplicate receipt rejected", "INSERT INTO payment VALUES (2,1,'R-1',1125);", 1062)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mysql_base", type=Path, help="Homebrew MySQL 8.4 installation directory")
    args = parser.parse_args()
    base = args.mysql_base.resolve(strict=True)
    mysqld = str(base / "bin/mysqld")
    mysql = str(base / "bin/mysql")
    password = "Pr0be!" + secrets.token_hex(24)
    with TemporaryDirectory(prefix="vl2-", dir="/private/tmp") as scratch:
        folder = Path(scratch)
        data = folder / "data"
        data.mkdir()
        socket = folder / "db.sock"
        log = folder / "server.log"
        startup = folder / "init.sql"
        options = folder / "client.cnf"
        for file in (startup, options):
            file.touch(mode=0o600)
        startup.write_text(
            f"CREATE DATABASE {SCHEMA};\n"
            f"CREATE USER '{ACCOUNT}'@'localhost' IDENTIFIED BY '{password}';\n"
            f"GRANT CREATE, SELECT, INSERT, UPDATE, DELETE, REFERENCES ON {SCHEMA}.* TO '{ACCOUNT}'@'localhost';\n"
            "ALTER USER 'root'@'localhost' ACCOUNT LOCK;\n"
        )
        options.write_text(
            f"[client]\nuser={ACCOUNT}\npassword={password}\nsocket={socket}\n"
            f"protocol=SOCKET\ndatabase={SCHEMA}\n",
        )
        server_options = [
            mysqld, "--no-defaults", f"--basedir={base}", f"--datadir={data}",
            f"--tmpdir={folder}", f"--log-error={log}", "--skip-networking", "--mysqlx=OFF",
            "--skip-log-bin", "--innodb-buffer-pool-size=64M", "--innodb-redo-log-capacity=64M",
            "--secure-file-priv=NULL",
        ]
        def diagnostic():
            return log.read_text().replace(password, "[redacted]")[-5000:] if log.exists() else ""

        initialized = subprocess.run(
            [*server_options, "--initialize-insecure"], capture_output=True, timeout=45, check=False,
        )
        if initialized.returncode:
            raise RuntimeError(f"Disposable MySQL initialization failed.\n{diagnostic()}")
        server = subprocess.Popen(
            [*server_options, f"--socket={socket}", f"--pid-file={folder/'server.pid'}", f"--init-file={startup}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        client = [mysql, f"--defaults-file={options}", "--no-login-paths", "-NBr",
                  "--skip-reconnect", "--connect-timeout=2"]
        try:
            for _ in range(60):
                if server.poll() is not None:
                    raise RuntimeError(f"Disposable MySQL startup failed.\n{diagnostic()}")
                if socket.exists() and subprocess.run(
                    [*client, "-e", "SELECT 1"], capture_output=True, timeout=3, check=False,
                ).returncode == 0:
                    break
                time.sleep(0.25)
            else:
                raise RuntimeError(f"Disposable MySQL did not accept the probe connection.\n{diagnostic()}")
            run_probes(client)
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
    print("isolation\tPASS\tDisposable server stopped and its data directory removed.")


if __name__ == "__main__":
    main()
