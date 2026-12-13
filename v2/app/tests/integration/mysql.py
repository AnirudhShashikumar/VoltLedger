"""Exercise guarded operations using only the isolated application's test logins."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from bootstrap import certified_catalog, checked_client, require

RUN = secrets.token_hex(5)
ADMIN = checked_client("test", "admin", True)
CONSUMER = checked_client("test", "consumer", True)
INSTALL = checked_client("test", "install")
SCOPES = ("voltledger", "voltledger_test", "voltledger_replay", "voltledger_v2",
          "voltledger_v2_test", "voltledger_v2_replay", "voltledger_v2_app_dev")
SESSION = "SET SESSION time_zone='+00:00';"
results = []


def check(label, actual):
    require(actual, label)
    results.append(label)


def failure(client, sql, code, contains=""):
    result = client.run(SESSION + sql)
    return result.returncode != 0 and f"ERROR {code} (" in result.stderr and contains in result.stderr


def query(client, sql):
    return client.query(SESSION + sql)


def history():
    return query(ADMIN, """
        SELECT bill_id,posted_amount_inr,
          (SELECT MAX(effective_month) FROM tariff WHERE effective_month<=opening_month)
        FROM bill WHERE bill_id<=72 ORDER BY bill_id;
    """)


def main():
    catalog = certified_catalog(INSTALL)
    check("Original catalog and constraints match", catalog.count("COLUMN\t")==42)
    for role in (ADMIN, CONSUMER, INSTALL):
        for schema in SCOPES:
            result = role.run("USE " + schema + ";")
            check(role.account.rsplit("_",1)[-1] + " isolated from " + schema,
                  result.returncode != 0 and re.search(r"ERROR (1044|1049)",result.stderr) is not None)
    for role in (ADMIN,CONSUMER):
        check(role.account.rsplit("_",1)[-1] + " denied direct UPDATE",
              failure(role, "UPDATE consumer SET full_name=full_name WHERE consumer_id=0;",1142))
        check(role.account.rsplit("_",1)[-1] + " denied direct DELETE",
              failure(role, "DELETE FROM consumer WHERE consumer_id=0;",1142))
    check("Consumer cannot execute admin routine",
          failure(CONSUMER,"CALL app_retire_meter(0);",1370))

    prefix = "VL-IT-" + RUN
    new_consumer = f"CALL app_create_consumer('{prefix}','Integration Consumer','DEMO-001',NULL,'Fictional ward');"
    consumer_id = int(query(ADMIN,new_consumer))
    check("Consumer create/read",query(CONSUMER,f"SELECT full_name FROM consumer WHERE consumer_id={consumer_id};")=="Integration Consumer")
    check("Duplicate consumer rejected",failure(ADMIN,new_consumer,1062))
    revision = query(ADMIN,f"SELECT SHA2(JSON_ARRAY(full_name,contact_phone,contact_email,postal_address,status),256) FROM consumer WHERE consumer_id={consumer_id};")
    update = f"CALL app_update_consumer({consumer_id},'{revision}','Updated Consumer','DEMO-002',NULL,'Fictional ward','ACTIVE');"
    query(ADMIN,update)
    check("Consumer update persists",query(CONSUMER,f"SELECT full_name FROM consumer WHERE consumer_id={consumer_id};")=="Updated Consumer")
    check("Stale update blocked", failure(ADMIN,update,1644,"Consumer changed or was removed"))
    query(ADMIN,f"CALL app_delete_consumer({consumer_id});")
    check("Eligible consumer delete persists",query(CONSUMER,f"SELECT COUNT(*) FROM consumer WHERE consumer_id={consumer_id};")=="0")
    check("Dependent consumer delete blocked",failure(ADMIN,"CALL app_delete_consumer(1);",1644,"Consumer has dependent records"))

    meter = int(query(ADMIN,f"CALL app_register_meter(1,'{prefix}-M','2026-10-01');"))
    check("Meter registration persists",query(CONSUMER,f"SELECT status FROM meter WHERE meter_id={meter};")=="ACTIVE")
    check("Unknown or retired meter rejected",failure(ADMIN,"CALL app_retire_meter(0);",1644))
    check("Unowned/inactive registration rejected",failure(ADMIN,f"CALL app_register_meter(18,'{prefix}-BAD','2026-10-01');",1644))
    check("Missing closing reading rejected",failure(ADMIN,f"CALL issue_bill({meter},'2026-10-01','2026-11-03',NULL);",1644,
                                                    "Both boundary observations are required"))
    query(ADMIN,f"CALL record_reading({meter},'2026-10-01','20.000',0);")
    check("Duplicate reading rejected",failure(ADMIN,f"CALL record_reading({meter},'2026-10-01','20.000',0);",1644))
    check("Decreasing reading rejected",failure(ADMIN,f"CALL record_reading({meter},'2026-11-01','19.999',0);",1644))
    query(ADMIN,f"CALL record_reading({meter},'2026-11-01','140.125',0);")
    query(ADMIN,f"CALL record_reading({meter},'2026-11-01','145.125',1);")
    check("Eligible reading correction persists",query(CONSUMER,f"SELECT cumulative_kwh FROM meter_reading WHERE meter_id={meter} ORDER BY reading_month;")=="20.000\n145.125")

    issue = SESSION + f"CALL issue_bill({meter},'2026-10-01','2026-11-03',NULL);"
    with ThreadPoolExecutor(max_workers=2) as workers:
        outcomes = list(workers.map(ADMIN.run,[issue,issue]))
    check("Concurrent duplicate issue: one commit, one rejection",
          sorted(result.returncode for result in outcomes)==[0,1] and
          any("Bill already exists" in result.stderr for result in outcomes))
    bill,closing,total = query(ADMIN,f"SELECT bill_id,closing_month,posted_amount_inr FROM bill WHERE meter_id={meter};").split("\t")
    expected = Decimal("100")*Decimal("3.10") + (Decimal("125.125")-100)*Decimal("4.65")
    expected = expected.quantize(Decimal(".01"),rounding=ROUND_HALF_UP)
    check("Generated closing month and independent Decimal bill total",closing=="2026-11-01" and Decimal(total)==expected)
    check("Posted reading correction rejected",failure(ADMIN,f"CALL record_reading({meter},'2026-11-01','146',1);",1644,"pins this observation"))
    before = history()
    future = query(ADMIN,"SELECT DATE_FORMAT(DATE_ADD(MAX(effective_month),INTERVAL 1 MONTH),'%Y-%m-%d') FROM tariff;")
    bad = json.dumps([{"lower_kwh":"5","rate_inr_per_kwh":"3"},{"lower_kwh":"60","rate_inr_per_kwh":"4"}])
    good = json.dumps([{"lower_kwh":"0","rate_inr_per_kwh":"3"},{"lower_kwh":"60","rate_inr_per_kwh":"4"}])
    check("Invalid new tariff rolls back",failure(ADMIN,f"CALL publish_tariff('{future}','{bad}');",1644) and
          query(ADMIN,f"SELECT COUNT(*) FROM tariff WHERE effective_month='{future}';")=="0")
    query(ADMIN,f"CALL publish_tariff('{future}','{good}');")
    check("New tariff persisted, historical applicability unchanged",query(ADMIN,f"SELECT COUNT(*) FROM tariff WHERE effective_month='{future}';")=="2" and history()==before)

    first = f"CALL post_payment({bill},'{prefix}-P1','100.00','CASH',NULL);"
    query(ADMIN,first)
    query(ADMIN,first)
    check("Partial payment and receipt replay are idempotent",query(ADMIN,f"SELECT COUNT(*),SUM(amount_inr) FROM payment WHERE bill_id={bill};")=="1\t100.00")
    check("Receipt reused with different amount rejected",
          failure(ADMIN,first.replace("100.00","101.00"),1644,"Receipt is already used"))
    remaining = expected - Decimal("100.00")
    with ThreadPoolExecutor(max_workers=2) as workers:
        outcomes = list(workers.map(ADMIN.run,[SESSION +
            f"CALL post_payment({bill},'{prefix}-P{index}','{remaining}','UPI',NULL);" for index in (2,3)]))
    check("Concurrent settlement: one success and one overpayment error",
          sorted(result.returncode for result in outcomes)==[0,1] and any("outstanding balance" in result.stderr for result in outcomes))
    check("Full settlement exactly matches stored amount",Decimal(query(CONSUMER,f"SELECT SUM(amount_inr) FROM payment WHERE bill_id={bill};"))==expected)
    check("Further payment prohibited",failure(ADMIN,f"CALL post_payment({bill},'{prefix}-P4','0.01','CASH',NULL);",1644,"outstanding balance"))
    check("Foreign bill complaint rejected",failure(CONSUMER,f"CALL file_complaint(2,{bill},'{prefix}-denied','Synthetic');",1644,"unavailable to this consumer"))
    linked = int(query(CONSUMER,f"CALL file_complaint(1,{bill},'{prefix}-linked','Synthetic complaint');"))
    general = int(query(CONSUMER,f"CALL file_complaint(1,NULL,'{prefix}-general','Synthetic complaint');"))
    check("Complaint context is exclusive for both entry paths",query(ADMIN,
          f"SELECT general_consumer_id,bill_id FROM complaint WHERE complaint_id IN ({linked},{general}) ORDER BY complaint_id;")==f"NULL\t{bill}\n1\tNULL")
    check("Complaint cannot use a stale expected state",failure(ADMIN,f"CALL transition_complaint({linked},'IN_PROGRESS','RESOLVED','Completed');",1644))
    query(ADMIN,f"CALL transition_complaint({linked},'OPEN','IN_PROGRESS',NULL);")
    query(ADMIN,f"CALL transition_complaint({linked},'IN_PROGRESS','RESOLVED','Completed');")
    check("Resolution persists",query(CONSUMER,f"SELECT status FROM complaint WHERE complaint_id={linked};")=="RESOLVED")
    query(ADMIN,f"CALL transition_complaint({general},'OPEN','RESOLVED','Completed directly');")
    check("Certified direct resolution persists",query(CONSUMER,f"SELECT status FROM complaint WHERE complaint_id={general};")=="RESOLVED")
    check("Resolved complaint stays terminal",failure(ADMIN,f"CALL transition_complaint({linked},'RESOLVED','IN_PROGRESS',NULL);",1644))
    query(ADMIN,f"CALL app_retire_meter({meter});")
    check("Retirement keeps existing bill and reading restrictions",query(ADMIN,f"SELECT status FROM meter WHERE meter_id={meter};")=="RETIRED" and
          query(ADMIN,f"SELECT COUNT(*) FROM bill WHERE meter_id={meter};")=="1" and
          failure(ADMIN,f"CALL record_reading({meter},'2026-12-01','170',0);",1644))
    check("Model still matches certified catalog",certified_catalog(INSTALL)==catalog)
    created = {"test_run":RUN,"date":date.today().isoformat(),"checks":results,"bill_inr":str(expected),
               "catalog_sha256":hashlib.sha256(catalog.encode()).hexdigest()}
    print(json.dumps(created,indent=2))


if __name__ == "__main__":
    main()
