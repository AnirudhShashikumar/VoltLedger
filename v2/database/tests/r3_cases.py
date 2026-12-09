"""Focused synthetic cases for R3. No R4 fixture data is installed."""

from contextlib import contextmanager
from decimal import Decimal
import re
import select
import subprocess
import time


METERS = tuple(910100 + n for n in range(36))
CONSUMERS = (910001, 910002)
ACADEMIC = """'[{"lower_kwh":"0","rate_inr_per_kwh":"3.00"},
                 {"lower_kwh":"100","rate_inr_per_kwh":"4.50"},
                 {"lower_kwh":"200","rate_inr_per_kwh":"6.00"},
                 {"lower_kwh":"300","rate_inr_per_kwh":"7.50"}]'"""
FRACTIONAL = """'[{"lower_kwh":"0","rate_inr_per_kwh":"1.0000"},
                   {"lower_kwh":"0.005","rate_inr_per_kwh":"1.2500"}]'"""
LOCK = "CONCAT('voltledger.tariff.', LEFT(SHA2(DATABASE(), 256), 46))"
WRITE_BILL = "INSERT INTO bill (meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES "


def sql_error(result):
    match = re.search(r"ERROR (\d+) \(([^)]+)\)(?: at line \d+)?: (.*)", result.stderr)
    return (int(match[1]), match[2], match[3]) if match else (0, "", result.stderr.strip())


def report(stream, case, group, observed):
    print(f"{case}\t{group}\tPASS\t{observed}", file=stream, flush=True)


class Cases:
    def __init__(self, evidence):
        self.evidence = evidence

    def check(self, case, group, client, sql, expected=""):
        result = client.run(sql)
        if isinstance(expected, int):
            code, state, message = sql_error(result)
            if result.returncode == 0 or code != expected:
                raise ValueError(f"{case}: expected MySQL {expected}, observed {code}: {message}")
            observed = f"MySQL {code} ({state}) {message}"
        else:
            actual = result.stdout.strip()
            if result.returncode != 0 or actual != expected:
                raise ValueError(f"{case}: expected {expected!r}, observed {actual!r} {result.stderr.strip()}")
            observed = actual.replace("\n", " | ").replace("\t", " / ") or "accepted"
        report(self.evidence, case, group, observed)


def start_process(client):
    return subprocess.Popen(
        [*client.command, "--unbuffered"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True,
    )


def read_marker(process, statement):
    process.stdin.write(statement + "\n")
    process.stdin.flush()
    if not select.select([process.stdout], [], [], 4)[0]:
        raise RuntimeError("Timed out waiting for a MySQL session marker")
    marker = process.stdout.readline().strip()
    if not marker:
        raise RuntimeError("MySQL session did not return its marker")
    return marker


def finish_input(process):
    process.stdin.close()
    process.stdin = None


def reap(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=4)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    for pipe in (process.stdin, process.stdout, process.stderr):
        if pipe is not None:
            pipe.close()


@contextmanager
def held_lock(owner, acquire, marker, release):
    blocker = start_process(owner)
    try:
        if read_marker(blocker, acquire) != str(marker):
            raise ValueError(f"Lock holder did not return {marker}")
        yield blocker
        blocker.stdin.write(release + "\n")
        finish_input(blocker)
        _, errors = blocker.communicate(timeout=8)
        if blocker.returncode:
            raise RuntimeError(f"Lock holder failed: {errors}")
    finally:
        reap(blocker)


def concurrent_calls(owner, runtime, statements, acquire, marker, release):
    peers = []
    try:
        with held_lock(owner, acquire, marker, release):
            identities = []
            for statement in statements:
                process = start_process(runtime)
                peers.append(process)
                identities.append(int(read_marker(process, "SELECT CONNECTION_ID();")))
                process.stdin.write(statement + "\n")
                finish_input(process)
            ids = ",".join(map(str, identities))
            observation = (
                f"SELECT ID, COMMAND, STATE FROM information_schema.PROCESSLIST "
                f"WHERE ID IN ({ids}) AND COMMAND <> 'Sleep';"
            )
            for _ in range(35):
                # MySQL can expose a definer routine under the owner's thread identity.
                visible = "\n".join(client.query(observation) for client in (runtime, owner))
                active = {int(row.split("\t")[0]) for row in visible.splitlines() if row}
                if active == set(identities):
                    break
                time.sleep(0.05)
            else:
                statuses = [(process.poll(), process.stderr.read() if process.poll() is not None else "")
                            for process in peers]
                raise RuntimeError(f"Competing sessions did not both reach MySQL: {visible!r}; {statuses!r}")
        results = []
        for process in peers:
            output, error = process.communicate(timeout=12)
            results.append(subprocess.CompletedProcess(process.args, process.returncode, output, error))
        return results
    finally:
        for process in peers:
            reap(process)


def cleanup(owner):
    meters = ",".join(map(str, METERS))
    people = ",".join(map(str, CONSUMERS))
    owner.query(f"""
SET SESSION foreign_key_checks=1;
START TRANSACTION;
DELETE c FROM complaint c LEFT JOIN bill b ON b.bill_id=c.bill_id
WHERE c.general_consumer_id IN ({people}) OR b.meter_id IN ({meters});
DELETE p FROM payment p JOIN bill b ON b.bill_id=p.bill_id WHERE b.meter_id IN ({meters});
DELETE FROM bill WHERE meter_id IN ({meters});
DELETE FROM meter_reading WHERE meter_id IN ({meters});
DELETE FROM meter WHERE meter_id IN ({meters});
DELETE FROM consumer WHERE consumer_id IN ({people});
DELETE FROM tariff WHERE effective_month IN ('2023-12-01','2024-01-01','2024-03-01','2024-04-01');
COMMIT;
""")


def run_cases(owner, runtime, evidence):
    cases = Cases(evidence)
    try:
        fixture_and_constraints(cases, owner, runtime)
        billing_cases(cases, owner, runtime)
        settlement_and_complaints(cases, owner, runtime)
    finally:
        cleanup(owner)
    cases.check("RT-01", "cleanup", owner,
                " UNION ALL ".join(f"SELECT COUNT(*) FROM {name}" for name in
                                   ("consumer", "meter", "meter_reading", "tariff", "bill", "payment", "complaint")),
                "\n".join(["0"] * 7))


def fixture_and_constraints(c, owner, runtime):
    consumer = """INSERT INTO consumer (consumer_id, consumer_ref, full_name, contact_phone, postal_address) VALUES """
    c.check("CN-01", "consumer", owner, consumer + "(910001,'R3-A','Synthetic A','0001','Test address'),"
            "(910002,'R3-B','Synthetic B','0002','Test address');"
            "SELECT status, contact_email FROM consumer WHERE consumer_id=910001;", "ACTIVE\tNULL")
    c.check("CN-02", "consumer", owner, "UPDATE consumer SET consumer_ref='R3-A' WHERE consumer_id=910002;", 1062)
    c.check("CN-03", "consumer", owner, "UPDATE consumer SET full_name=NULL WHERE consumer_id=910001;", 1048)
    c.check("CN-04", "consumer", owner, "UPDATE consumer SET status='active' WHERE consumer_id=910001;", 3819)
    c.check("CN-05", "consumer", owner, "UPDATE consumer SET contact_email=' ' WHERE consumer_id=910001;", 3819)
    for case, column in enumerate(("consumer_ref", "full_name", "contact_phone", "postal_address"), 6):
        c.check(f"CN-{case:02d}", "consumer", owner, f"UPDATE consumer SET {column}=' ' WHERE consumer_id=910002;", 3819)

    meters = ", ".join(
        f"({meter},{CONSUMERS[int(meter == METERS[31])]},'R3-{meter}','2023-10-01')"
        for meter in METERS
    )
    c.check("MT-01", "meter", owner,
            f"INSERT INTO meter (meter_id,consumer_id,meter_number,installed_on) VALUES {meters};"
            "SELECT consumer_id, status FROM meter WHERE meter_id=910100;", "910001\tACTIVE")
    c.check("MT-02", "meter", owner, "UPDATE meter SET consumer_id=990000 WHERE meter_id=910100;", 1452)
    c.check("MT-03", "meter", owner, "UPDATE meter SET meter_number='R3-910100' WHERE meter_id=910101;", 1062)
    c.check("MT-04", "meter", owner, "DELETE FROM consumer WHERE consumer_id=910001;", 1451)
    c.check("MT-05", "meter", owner, "UPDATE meter SET meter_number='' WHERE meter_id=910100;", 3819)
    c.check("MT-06", "meter", owner, "UPDATE meter SET status='INVALID' WHERE meter_id=910100;", 3819)
    c.check("CN-10", "consumer", owner, "START TRANSACTION;" + consumer +
            "(910003,'R3-DELETE','Unused synthetic','0000','Test address');"
            "DELETE FROM consumer WHERE consumer_id=910003; SELECT ROW_COUNT(); ROLLBACK;", "1")

    reading = "INSERT INTO meter_reading (meter_id,reading_month,cumulative_kwh) VALUES "
    c.check("RD-01", "reading", runtime, "CALL record_reading(910120,'2023-10-01','12.000',0);"
            "CALL record_reading(910120,'2023-12-01','16.000',0);CALL record_reading(910120,'2023-11-01','13.000',0);")
    c.check("RD-02", "reading", owner, reading + "(910120,'2023-11-01',14);", 1062)
    c.check("RD-03", "reading", owner, reading + "(910120,'2023-11-02',14);", 3819)
    c.check("RD-04", "reading", owner, reading + "(910120,'2024-01-01',-1);", 3819)
    c.check("RD-05", "reading", owner, reading + "(999999,'2024-02-01',1);", 1452)
    c.check("RD-06", "reading", runtime, "CALL record_reading(910120,'2023-11-01','17',1);", 1644)
    c.check("RD-07", "reading", runtime, "CALL record_reading(910120,'2023-11-01','11',1);", 1644)
    c.check("RD-08", "reading", runtime, "CALL record_reading(910120,'2023-11-01','13.0001',1);", 1644)
    c.check("RD-09", "reading", runtime, "CALL record_reading(910120,'2999-01-01','13',0);", 1644)
    c.check("RD-10", "reading", runtime, "CALL record_reading(910120,'2023-09-01','1',0);", 1644)
    stamp = owner.query("SELECT recorded_at FROM meter_reading WHERE meter_id=910120 AND reading_month='2023-11-01';")
    c.check("RD-11", "reading", runtime, "CALL record_reading(910120,'2023-11-01','14',1);"
            "SELECT cumulative_kwh,recorded_at FROM meter_reading WHERE meter_id=910120 AND reading_month='2023-11-01';",
            f"14.000\t{stamp}")
    c.check("RD-12", "reading", owner, "DELETE FROM meter WHERE meter_id=910120;", 1451)
    c.check("RD-13", "reading", owner, reading + "(910130,'2023-12-01',5),(910131,'2024-01-01',16);")
    c.check("RD-14", "reading", owner, "UPDATE meter SET installed_on='2023-09-18' WHERE meter_id=910121;")
    c.check("RD-15", "reading", runtime, "CALL record_reading(910121,'2023-09-01','12.000',0);", 1644)
    c.check("RD-16", "reading", runtime, "CALL record_reading(910121,'2023-10-01','12.000',0);")
    c.check("RD-17", "reading", owner, "UPDATE meter SET status='RETIRED' WHERE meter_id=910121;")
    c.check("RD-18", "reading", runtime, "CALL record_reading(910121,'2023-11-01','13.000',0);", 1644)

    c.check("TA-01", "tariff", runtime, "CALL issue_bill(910120,'2023-11-01','2023-12-02',NULL);", 1644)
    c.check("TA-02", "tariff", runtime, f"CALL publish_tariff('2023-12-01',{ACADEMIC});"
            "SELECT lower_kwh, LEAD(lower_kwh) OVER(ORDER BY lower_kwh),rate_inr_per_kwh FROM tariff;",
            "0.000\t100.000\t3.0000\n100.000\t200.000\t4.5000\n"
            "200.000\t300.000\t6.0000\n300.000\tNULL\t7.5000")
    c.check("TA-03", "tariff", owner,
            "INSERT INTO tariff(effective_month,lower_kwh,rate_inr_per_kwh) VALUES ('2023-12-01',100,6);", 1062)
    for case, values in (
        ("TA-04", "'2024-01-01',0,0"), ("TA-05", "'2024-01-02',0,2"), ("TA-06", "'2024-01-01',-1,2"),
    ):
        c.check(case, "tariff", owner,
                f"INSERT INTO tariff(effective_month,lower_kwh,rate_inr_per_kwh) VALUES ({values});", 3819)
    for case, payload, error in (
        ("TA-07", ACADEMIC.replace('"lower_kwh":"0"', '"lower_kwh":"1"'), 1644),
        ("TA-08", FRACTIONAL.replace('"1.2500"', '"0.5000"'), 1644),
        ("TA-09", FRACTIONAL.replace('"0.005"', '"0"'), 1062),
        ("TA-10", FRACTIONAL.replace('"1.2500"', '"1.0000"'), 1644),
        ("TA-11", FRACTIONAL.replace('"0.005"', '"0.0005"'), 1644),
        ("TA-12", """'[{"lower_kwh":"0","rate_inr_per_kwh":"3.00"}]'""", 1644),
    ):
        c.check(case, "tariff", runtime, f"CALL publish_tariff('2024-01-01',{payload});", error)
    c.check("TA-13", "tariff", owner, "SELECT COUNT(*) FROM tariff WHERE effective_month='2024-01-01';", "0")
    c.check("TA-14", "tariff", runtime, f"CALL publish_tariff('2023-12-01',{ACADEMIC});", 1644)
    c.check("TA-15", "tariff", runtime, "UPDATE tariff SET rate_inr_per_kwh=9 WHERE lower_kwh=0;", 1142)
    c.check("TA-16", "tariff", runtime, "DELETE FROM tariff WHERE effective_month='2023-12-01';", 1142)
    c.check("TA-17", "tariff", runtime,
            "INSERT INTO tariff(effective_month,lower_kwh,rate_inr_per_kwh) VALUES ('2023-12-01',350,9);", 1142)


def billing_cases(c, owner, runtime):
    c.check("BL-01", "bill", owner, WRITE_BILL + "(910130,'2023-12-01','2024-01-02','2024-01-17',10);", 1452)
    c.check("BL-02", "bill", owner, WRITE_BILL + "(910131,'2023-12-01','2024-01-02','2024-01-17',10);", 1452)
    for case, meter in (("BL-03", 910130), ("BL-04", 910131)):
        c.check(case, "bill", runtime, f"CALL issue_bill({meter},'2023-12-01','2024-01-02',NULL);", 1644)
    c.check("BL-05", "bill", owner,
            "INSERT INTO meter_reading(meter_id,reading_month,cumulative_kwh) "
            "VALUES (910132,'2023-12-01',30),(910132,'2024-01-01',25);")
    c.check("BL-06", "bill", runtime, "CALL issue_bill(910132,'2023-12-01','2024-01-02',NULL);", 1644)
    c.check("BL-07", "bill", runtime, "CALL issue_bill(999999,'2023-12-01','2024-01-02',NULL);", 1644)
    c.check("BL-08", "bill", runtime, "CALL issue_bill(910100,'2023-12-01','2023-12-31',NULL);", 1644)
    c.check("BL-09", "bill", runtime, "CALL issue_bill(910100,'2023-12-01','2999-01-01',NULL);", 1644)

    prices = (("0","0.00"), ("50","150.00"), ("100","300.00"), ("150","525.00"),
              ("200","750.00"), ("250","1050.00"), ("300","1350.00"), ("350","1725.00"),
              ("400","2100.00"), ("0.005","0.02"), ("100.010","300.05"))
    for n, (usage, charge) in enumerate(prices):
        meter = METERS[n]
        runtime.query(f"CALL record_reading({meter},'2023-12-01','0.000',0); "
                      f"CALL record_reading({meter},'2024-01-01','{usage}',0);")
        actual = runtime.query(f"CALL issue_bill({meter},'2023-12-01','2024-01-02',NULL);").split("\t")
        if actual[1:] != ["2023-12-01", f"{Decimal(usage):.3f}", charge]:
            raise ValueError(f"Unexpected pricing: {usage}, {actual}")
        report(c.evidence, f"SL-{n+1:02d}", "slab billing", f"{usage} kWh = INR {charge}")
    c.check("BL-10", "bill", runtime,
            "SELECT closing_month, due_on FROM bill WHERE meter_id=910100;", "2024-01-01\t2024-01-17")
    c.check("BL-11", "bill", owner, WRITE_BILL + "(910100,'2023-12-01','2024-01-02','2024-01-17',0);", 1062)
    c.check("BL-12", "bill", runtime, "CALL issue_bill(910100,'2023-12-01','2024-01-02',NULL);", 1644)
    c.check("BL-13", "bill", owner, "UPDATE bill SET due_on=issued_on WHERE meter_id=910100;", 3819)
    c.check("BL-14", "bill", owner,
            "DELETE FROM meter_reading WHERE meter_id=910100 AND reading_month='2024-01-01';", 1451)
    c.check("BL-15", "bill", runtime, "CALL record_reading(910100,'2023-12-01','1',1);", 1644)
    c.check("BL-16", "bill", owner, "UPDATE bill SET closing_month='2024-02-01' WHERE meter_id=910100;", 3105)
    c.check("BL-17", "bill", owner, "UPDATE bill SET closing_month=NULL WHERE meter_id=910100;", 3105)
    c.check("BL-18", "bill", owner, "UPDATE bill SET posted_amount_inr=-1 WHERE meter_id=910100;", 3819)
    c.check("BL-19", "bill", runtime, "CALL issue_bill(910120,'2023-12-01','2024-01-02','2024-01-02');", 1644)
    c.check("BL-20", "bill", runtime, "CALL record_reading(910100,'2024-01-01','1',1);", 1644)

    c.check("TA-18", "tariff", runtime, f"CALL publish_tariff('2024-01-01',{FRACTIONAL});")
    c.check("TA-19", "tariff", runtime, """
SELECT posted_amount_inr,
       (SELECT MAX(effective_month) FROM tariff WHERE effective_month <= opening_month)
FROM bill WHERE meter_id=910107;""", "1725.00\t2023-12-01")
    runtime.query("CALL record_reading(910100,'2024-02-01','0.009',0);"
                  "CALL record_reading(910100,'2024-03-01','0.009',0);")
    actual = runtime.query("CALL issue_bill(910100,'2024-01-01','2024-02-02',NULL);").split("\t")
    if actual[1:] != ["2024-01-01", "0.009", "0.02"]:
        raise ValueError(f"Unexpected per-slab rounding: {actual}")
    report(c.evidence, "SL-12", "slab billing", "0.009 kWh = INR 0.02 from two separately rounded INR 0.005 charges")
    runtime.query("CALL issue_bill(910100,'2024-02-01','2024-03-01','2024-03-20');")
    c.check("BL-21", "bill", runtime,
            "SELECT closing_month,due_on,posted_amount_inr FROM bill WHERE meter_id=910100 AND opening_month='2024-02-01';",
            "2024-03-01\t2024-03-20\t0.00")
    c.check("TA-20", "tariff", runtime, f"CALL publish_tariff('2024-02-01',{ACADEMIC});", 1644)
    c.check("TA-21", "tariff", runtime, f"CALL publish_tariff('2024-03-01',{ACADEMIC});")

    runtime.query("CALL record_reading(910133,'2024-04-01','0',0);"
                  "CALL record_reading(910133,'2024-05-01','100',0);")
    race = concurrent_calls(
        owner, runtime,
        [f"CALL publish_tariff('2024-04-01',{FRACTIONAL});",
         "CALL issue_bill(910133,'2024-04-01','2024-05-01',NULL);"],
        f"SELECT GET_LOCK({LOCK},3);", 1, f"DO RELEASE_LOCK({LOCK});",
    )
    publish, issue = race
    issue_row = issue.stdout.strip().split("\t")
    expected = (
        ["2024-04-01", "100.000", "125.00"] if publish.returncode == 0
        else ["2024-03-01", "100.000", "300.00"]
    )
    if issue.returncode or issue_row[1:] != expected or (publish.returncode and sql_error(publish)[0] != 1644):
        raise ValueError(f"Publication/issue order inconsistent: {race}")
    report(c.evidence, "TA-22", "tariff concurrency",
           f"Both callers queued on shared lock; bill applied {issue_row[1]} at INR {issue_row[3]}; "
           f"publication {'committed first' if publish.returncode == 0 else 'rejected after bill posted'}")

    runtime.query("CALL record_reading(910133,'2024-06-01','150',0);")
    issue_may = "CALL issue_bill(910133,'2024-05-01','2024-06-01',NULL);"
    race = concurrent_calls(owner, runtime, [issue_may, issue_may],
                            f"SELECT GET_LOCK({LOCK},3);", 1, f"DO RELEASE_LOCK({LOCK});")
    rejected = [sql_error(result) for result in race if result.returncode]
    if len(rejected) != 1 or rejected[0][0] != 1644 or "already exists" not in rejected[0][2]:
        raise ValueError(f"Concurrent duplicate issuance was not rejected: {race}")
    c.check("BL-22", "bill concurrency", owner,
            "SELECT COUNT(*) FROM bill WHERE meter_id=910133 AND opening_month='2024-05-01';", "1")
    report(c.evidence, "BL-23", "bill concurrency", "Two qualifying callers waited; one bill committed")


def settlement_and_complaints(c, owner, runtime):
    bill = int(owner.query("SELECT bill_id FROM bill WHERE meter_id=910107;"))
    zero = int(owner.query("SELECT bill_id FROM bill WHERE meter_id=910100 AND opening_month='2023-12-01';"))
    partial = f"CALL post_payment({bill},'R3-PARTIAL','600.00','UPI','2024-01-02 06:00:00');"
    first = runtime.query(partial).split("\t")
    if first[1:] != ["0", "600.00", "1125.00", "PARTIALLY_PAID"]:
        raise ValueError(f"Partial payment result: {first}")
    report(c.evidence, "PY-01", "payment", "INR 600.00 posted; INR 1125.00 outstanding; PARTIALLY_PAID")
    c.check("PY-02", "payment", runtime, partial, f"{first[0]}\t1\t600.00\t1125.00\tPARTIALLY_PAID")
    c.check("PY-03", "payment", owner,
            f"INSERT INTO payment(bill_id,receipt_ref,amount_inr,method) VALUES ({bill},'R3-PARTIAL',1,'CASH');", 1062)
    c.check("PY-04", "payment", runtime, f"CALL post_payment({bill},'R3-PARTIAL','1','UPI',NULL);", 1644)
    for case, amount in (("PY-05", "-1"), ("PY-06", "0"), ("PY-07", "1125.01"), ("PY-08", "0.005")):
        c.check(case, "payment", runtime, f"CALL post_payment({bill},'R3-BAD','{amount}','CASH',NULL);", 1644)
    c.check("PY-09", "payment", runtime, f"CALL post_payment({zero},'R3-ZERO','1','CASH',NULL);", 1644)
    c.check("PY-10", "payment", runtime, "CALL post_payment(999999,'R3-NO-BILL','1','CASH',NULL);", 1644)
    c.check("PY-11", "payment", runtime,
            f"CALL post_payment({bill},'R3-OLD','1','CASH','2023-12-31 23:00:00');", 1644)
    for case, receipt, amount, method, error in (
        ("PY-12", "R3-DBNEG", -1, "CASH", 3819), ("PY-13", "R3-DBZERO", 0, "CASH", 3819),
        ("PY-14", "R3-DBMETHOD", 1, "cash", 3819), ("PY-15", " ", 1, "CASH", 3819),
    ):
        c.check(case, "payment", owner,
                f"INSERT INTO payment(bill_id,receipt_ref,amount_inr,method) VALUES ({bill},'{receipt}',{amount},'{method}');",
                error)
    final = runtime.query(f"CALL post_payment({bill},'R3-FULL','1125.00','BANK_TRANSFER',NULL);").split("\t")
    if final[1:] != ["0", "1725.00", "0.00", "PAID"]:
        raise ValueError(f"Settlement result: {final}")
    report(c.evidence, "PY-16", "payment", "INR 1125.00 posted; INR 1725.00 settled; PAID")
    c.check("PY-17", "payment", runtime, f"CALL post_payment({bill},'R3-EXTRA','0.01','CASH',NULL);", 1644)
    c.check("PY-18", "payment", runtime, "UPDATE payment SET amount_inr=1 WHERE receipt_ref='R3-PARTIAL';", 1142)

    competing_bill = int(owner.query("SELECT bill_id FROM bill WHERE meter_id=910102;"))
    race = concurrent_calls(
        owner, runtime,
        [f"CALL post_payment({competing_bill},'R3-RACE-{n}','200.00','CASH',NULL);" for n in (1, 2)],
        f"START TRANSACTION; SELECT bill_id FROM bill WHERE bill_id={competing_bill} FOR UPDATE;",
        competing_bill, "COMMIT;",
    )
    passed = [result for result in race if result.returncode == 0]
    rejected = [sql_error(result) for result in race if result.returncode]
    if len(passed) != 1 or len(rejected) != 1 or rejected[0][0] != 1644 or "outstanding balance" not in rejected[0][2]:
        raise ValueError(f"Unexpected concurrent payment results: {race}")
    c.check("PY-19", "payment concurrency", owner,
            f"SELECT COUNT(*),SUM(amount_inr) FROM payment WHERE bill_id={competing_bill};", "1\t200.00")
    report(c.evidence, "PY-20", "payment concurrency", "Two sessions waited behind the bill lock; "
           "one INR 200.00 payment committed and the other was rejected as overpayment on an INR 300.00 bill")
    c.check("PY-21", "payment", owner,
            "INSERT INTO payment(bill_id,receipt_ref,amount_inr,method) VALUES (999999,'R3-ORPHAN',1,'CASH');", 1452)

    direct = int(runtime.query("CALL file_complaint(910002,NULL,'General','Synthetic general case');"))
    linked = int(runtime.query(f"CALL file_complaint(910001,{bill},'Bill','Synthetic bill case');"))
    c.check("CP-01", "complaint", runtime, f"""
SELECT COALESCE(c.general_consumer_id,m.consumer_id), c.status
FROM complaint c LEFT JOIN bill b ON b.bill_id=c.bill_id LEFT JOIN meter m ON m.meter_id=b.meter_id
WHERE c.complaint_id IN ({direct},{linked}) ORDER BY c.complaint_id;
""", "910002\tOPEN\n910001\tOPEN")
    c.check("CP-02", "complaint", runtime, f"CALL file_complaint(910002,{bill},'Wrong owner','Synthetic');", 1644)
    c.check("CP-03", "complaint", owner, f"UPDATE complaint SET general_consumer_id=910001 WHERE complaint_id={linked};", 3819)
    c.check("CP-04", "complaint", owner, f"UPDATE complaint SET bill_id=NULL WHERE complaint_id={linked};", 3819)
    c.check("CP-05", "complaint", owner, f"UPDATE complaint SET bill_id=999999 WHERE complaint_id={linked};", 1452)
    c.check("CP-06", "complaint", owner, f"UPDATE complaint SET status='INVALID' WHERE complaint_id={linked};", 3819)
    c.check("CP-07", "complaint", owner, f"UPDATE complaint SET status='RESOLVED' WHERE complaint_id={linked};", 3819)
    c.check("CP-08", "complaint", owner, f"UPDATE complaint SET resolution_note='Premature' WHERE complaint_id={linked};", 3819)
    c.check("CP-09", "complaint", runtime,
            f"CALL transition_complaint({linked},'OPEN','IN_PROGRESS',NULL);"
            f"CALL transition_complaint({linked},'IN_PROGRESS','RESOLVED','Readings verified');"
            f"SELECT status,resolved_at >= opened_at,resolution_note FROM complaint WHERE complaint_id={linked};",
            "RESOLVED\t1\tReadings verified")
    c.check("CP-10", "complaint", runtime, f"CALL transition_complaint({linked},'RESOLVED','IN_PROGRESS',NULL);", 1644)
    c.check("CP-11", "complaint", runtime, f"CALL transition_complaint({direct},'IN_PROGRESS','RESOLVED','Done');", 1644)
    c.check("CP-12", "complaint", owner, f"UPDATE complaint SET subject='' WHERE complaint_id={linked};", 3819)
    c.check("CP-13", "complaint", owner, f"UPDATE complaint SET description='' WHERE complaint_id={linked};", 3819)
    c.check("CP-14", "complaint", owner, f"UPDATE complaint SET general_consumer_id=999999 WHERE complaint_id={direct};", 1452)
    c.check("CP-15", "complaint", owner, f"UPDATE complaint SET resolved_at=opened_at-INTERVAL 1 SECOND "
            f"WHERE complaint_id={linked};", 3819)
    c.check("CP-16", "complaint", runtime,
            f"CALL transition_complaint({direct},'OPEN','RESOLVED',NULL);", 3819)
    c.check("CP-17", "complaint", runtime,
            f"CALL transition_complaint({direct},'OPEN','RESOLVED','Resolved directly');")
    c.check("CP-18", "complaint", owner, f"DELETE FROM bill WHERE bill_id={bill};", 1451)
    contested = int(runtime.query("CALL file_complaint(910002,NULL,'Concurrent','Synthetic');"))
    race = concurrent_calls(
        owner, runtime,
        [f"CALL transition_complaint({contested},'OPEN','RESOLVED','Resolution {index}');" for index in (1, 2)],
        f"START TRANSACTION; SELECT complaint_id FROM complaint WHERE complaint_id={contested} FOR UPDATE;",
        contested, "COMMIT;",
    )
    rejected = [sql_error(result) for result in race if result.returncode]
    if len(rejected) != 1 or rejected[0][0] != 1644 or "state has changed" not in rejected[0][2]:
        raise ValueError(f"Contested complaint transition was not rejected: {race}")
    c.check("CP-19", "complaint concurrency", owner,
            f"SELECT status,resolution_note IN ('Resolution 1','Resolution 2') FROM complaint WHERE complaint_id={contested};",
            "RESOLVED\t1")
    report(c.evidence, "CP-20", "complaint concurrency", "Two qualifying callers waited; one resolution committed")
    c.check("SG-01", "privileges", runtime, "SET SESSION foreign_key_checks=0;"
            f"CALL post_payment({bill},'R3-OFF','1','CASH',NULL);", 1644)
    c.check("SG-02", "privileges", runtime, "SET autocommit=0; CALL record_reading(910100,'2024-04-01','1',0);", 1644)
    c.check("SG-03", "transactions", runtime, "START TRANSACTION; "
            "CALL record_reading(910100,'2024-04-01','1',0);", 1568)
    c.check("SG-04", "privileges", runtime, "UPDATE meter_reading SET cumulative_kwh=1;", 1142)
    c.check("SG-05", "privileges", runtime,
            f"INSERT INTO payment(bill_id,receipt_ref,amount_inr,method) VALUES ({bill},'R3-DIRECT',1,'CASH');", 1142)
