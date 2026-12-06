#!/usr/bin/env python3
"""Load or independently audit the D4 seed against the dedicated MySQL targets."""

import argparse
from calendar import monthrange
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "database/seeds/001_demo_data.sql"
D2_METADATA = ROOT / "docs/evidence/database/D2_SCHEMA_METADATA.tsv"
MODEL = runpy.run_path(str(ROOT / "docs/database/diagrams/render_relational.py"))
DICTIONARY = MODEL["read_dictionary"]()
FKS = MODEL["read_fks"]()
TARGETS = {"test": ("voltledger_test", "voltledger_test@localhost"), "dev": ("voltledger", "anirudh@localhost")}
EXPECTED_COUNTS = dict(zip(DICTIONARY, (18, 17, 18, 18, 54, 2, 8, 36, 118, 32, 18, 49, 144)))
IST = timezone(timedelta(hours=5, minutes=30))
AS_OF = datetime(2026, 12, 6, 12, tzinfo=IST)
CRUD_REF = "CV-D5-CRUD"
BASELINE_EXAMPLES = {0: 10000, 100000: 40000, 200000: 85000, 300000: 145000,
                     301000: 145750, 350000: 182500, 5: 10002, 100010: 40005}
EXPECTED_TARIFFS = {
    "2026-10-01": (10000, (30000, 45000, 60000, 75000)),
    "2026-11-01": (11000, (32000, 48000, 62000, 78000)),
}
SCOPE = {
    "ISSUE_INVITATION": "ENROLLMENT_INVITATION", "REDEEM_INVITATION": "ENROLLMENT_INVITATION",
    "REVOKE_INVITATION": "ENROLLMENT_INVITATION", "COMMISSION_METER": "METER",
    "RECORD_LATE_READING": "METER_READING", "PUBLISH_TARIFF": "TARIFF_VERSION",
    "ISSUE_BILL": "BILL", "POST_PAYMENT": "PAYMENT", "OPEN_COMPLAINT": "COMPLAINT",
    "REOPEN_COMPLAINT": "COMPLAINT", "DEACTIVATE_CONSUMER": "CONSUMER",
}
SESSION_SQL = (
    "SET SESSION time_zone = '+00:00';\n"
    "SELECT '_session', JSON_ARRAY(DATABASE(), CURRENT_USER(), VERSION(), @@session.time_zone, "
    "@@session.foreign_key_checks, @@session.sql_mode);\n"
)


def mysql(mode, source):
    binary = shutil.which("mysql") or "/opt/homebrew/opt/mysql@8.4/bin/mysql"
    cmd = [binary, f"--login-path=voltledger-d2-{mode}", "--protocol=SOCKET", "--socket=/tmp/mysql.sock",
           f"--database={TARGETS[mode][0]}", "--default-character-set=utf8mb4", "--batch", "--raw",
           "--skip-column-names", "--skip-reconnect", "--skip-force"]
    result = subprocess.run(cmd, input=source, capture_output=True, text=True)
    if result.returncode or result.stderr:
        raise SystemExit(f"{mode} MySQL command failed (exit {result.returncode}): {result.stderr.strip()}")
    return result.stdout


def snapshot_queries():
    statements = []
    for table, fields in DICTIONARY.items():
        # Hash binary fixture fields inside MySQL. No opaque bytes leave the database.
        values = [f"SHA2(`{name}`, 256)" if "BINARY" in kind else f"`{name}`" for name, kind, _, _ in fields]
        keys = [f"`{name}`" for name, _, _, key in fields if "PK" in key]
        statements.append(f"SELECT '{table}', JSON_ARRAY({', '.join(values)}) FROM {table} ORDER BY {', '.join(keys)};")
    return "\n".join(statements)


def validate_session(mode, session):
    strict_modes = {"STRICT_TRANS_TABLES", "STRICT_ALL_TABLES"}
    if (session is None or tuple(session[:2]) != TARGETS[mode] or not session[2].startswith("8.4.")
            or session[3:5] != ["+00:00", 1] or not strict_modes.intersection(session[5].split(","))):
        raise SystemExit(f"Unexpected session or schema: {session!r}")


def collect(mode, prefix="START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;"):
    raw = mysql(mode, "\n".join((SESSION_SQL, prefix, snapshot_queries(), "ROLLBACK;")))
    tables = {table: [] for table in DICTIONARY}
    hashes = {table: sha256() for table in DICTIONARY}
    session = None
    for line in raw.splitlines():
        table, json_value = line.split("\t", 1)
        values = json.loads(json_value, parse_float=Decimal)
        if table == "_session":
            session = values
            continue
        hashes[table].update(json_value.encode("utf-8") + b"\n")
        tables[table].append(dict(zip((field[0] for field in DICTIONARY[table]), values)))
    validate_session(mode, session)
    counts = {table: len(rows) for table, rows in tables.items()}
    digest = sha256()
    for table, hasher in hashes.items():
        digest.update(f"{table}\t{counts[table]}\t{hasher.hexdigest()}\n".encode())
    return tables, counts, digest.hexdigest(), hashes, session


def indexed(rows, field):
    return {row[field]: row for row in rows}


def grouped(rows, field):
    groups = defaultdict(list)
    for row in rows:
        groups[row[field]].append(row)
    return groups


def local_instant(value):
    return datetime.fromisoformat(value).replace(tzinfo=timezone.utc).astimezone(IST)


def scaled(value, multiplier):
    # Reject unexpected scale before converting to the independent integer ledger.
    exact = Decimal(value) * multiplier
    if exact != exact.to_integral_value():
        raise ValueError(f"Unexpected stored scale: {value!r} at scale {multiplier}")
    return int(exact)


class Findings:
    def __init__(self):
        self.checked = Counter()
        self.errors = defaultdict(list)

    def check(self, section, valid, detail):
        self.checked[section] += 1
        if not valid:
            self.errors[section].append(str(detail))

    def report(self):
        for section, checked in self.checked.items():
            issues = self.errors[section]
            print(f"CHECK\t{section}\t{checked}\t{len(issues)}")
            for issue in issues:
                print(f"VIOLATION\t{section}\t{issue}")
        if any(self.errors.values()):
            raise SystemExit("D4 seed integrity checks failed.")


def verify_enrollment(tables, findings, consumers, accounts):
    accounts_by_owner = {row["consumer_id"]: row for row in accounts.values() if row["consumer_id"] is not None}
    disabled_digest = sha256(b"VOLTLEDGER-D4-LOGIN-DISABLED").hexdigest()
    for row in accounts.values():
        findings.check("synthetic account and linked profile",
                       row["login_email"].endswith("@voltledger.example.invalid")
                       and row["credential_verifier"] == disabled_digest
                       and (row["consumer_id"] is None or row["consumer_id"] in consumers), row["account_ref"])
    counts = Counter()
    redeemed_subjects = set()
    for consumer, grants in grouped(tables["enrollment_invitations"], "consumer_id").items():
        prior_terminal = None
        for row in sorted(grants, key=lambda r: r["issued_at"]):
            ref = row["invitation_ref"]
            issued = local_instant(row["issued_at"])
            expiry = issued + timedelta(hours=24)
            revoked = local_instant(row["revoked_at"]) if row["revoked_at"] else None
            redeemed = local_instant(row["redeemed_at"]) if row["redeemed_at"] else None
            issuer = accounts[row["issuer_account_id"]]
            findings.check("invitation issuer, timeline and allowed state",
                           issuer["consumer_id"] is None and issuer["access_state"] == "ENABLED"
                           and issued <= AS_OF and row["intended_login_email"].endswith("@voltledger.example.invalid")
                           and consumers[consumer]["operational_state"] == "ACTIVE"
                           and (prior_terminal is None or prior_terminal <= issued)
                           and not (revoked and redeemed)
                           and (revoked is None or issued <= revoked <= AS_OF)
                           and (redeemed is None or issued <= redeemed < expiry and redeemed <= AS_OF), ref)
            if redeemed:
                counts["redeemed"] += 1
                account = accounts_by_owner.get(consumer)
                findings.check("redeemed grant matches its unique account",
                               account and account["login_email"] == row["intended_login_email"]
                               and consumer not in redeemed_subjects, ref)
                redeemed_subjects.add(consumer)
            elif revoked:
                counts["revoked"] += 1
            elif expiry <= AS_OF:
                counts["expired"] += 1
            else:
                counts["pending"] += 1
                findings.check("live invitation has verifier and unenrolled subject",
                               row["token_verifier"] is not None and consumer not in accounts_by_owner, ref)
            prior_terminal = revoked or redeemed or expiry
    findings.check("each consumer account follows redemption", redeemed_subjects == set(accounts_by_owner), redeemed_subjects)
    findings.check("enrollment scenario coverage", counts == {"redeemed": 15, "expired": 1, "revoked": 1, "pending": 1}, counts)
    return counts


def verify_meters(tables, findings, meters, audit):
    by_meter = grouped(tables["meter_readings"], "meter_id")
    late = {}
    baselines = {}
    closes = {}
    for mid, meter in meters.items():
        serial = meter["serial_number"]
        commissioned = meter["commissioned_from"]
        observations = sorted(by_meter[mid], key=lambda r: (r["slot_month"], r["reading_kind"]))
        findings.check("commissioned baseline and two exact closing slots",
                       [(r["slot_month"], r["reading_kind"]) for r in observations] ==
                       [(commissioned, "BASELINE"), ("2026-10-01", "CLOSING"), ("2026-11-01", "CLOSING")], serial)
        if meter["predecessor_meter_id"] is not None:
            previous_meter = meters[meter["predecessor_meter_id"]]
            findings.check("replacement ownership and boundary", previous_meter["consumer_id"] == meter["consumer_id"]
                           and previous_meter["retired_on"] == commissioned and previous_meter is not meter, serial)
        previous = -1
        for reading in observations:
            slot = date.fromisoformat(reading["slot_month"])
            recorded = local_instant(reading["recorded_at"])
            is_baseline = reading["reading_kind"] == "BASELINE"
            captured = slot if is_baseline else slot.replace(day=monthrange(slot.year, slot.month)[1])
            value = scaled(reading["cumulative_kwh"], 1000)
            findings.check("reading chronology and nondecreasing cumulative register",
                           captured <= recorded.date() and recorded <= AS_OF and value >= previous
                           and date.fromisoformat(commissioned) <= captured
                           and (meter["retired_on"] is None or captured < date.fromisoformat(meter["retired_on"])),
                           reading["reading_id"])
            previous = value
            if is_baseline:
                baselines[mid] = reading
                require_audit(findings, audit, "COMMISSION_METER", serial, recorded)
            else:
                closes[mid, slot.isoformat()] = reading
                if captured < recorded.date():
                    late[f"{serial}/{slot:%Y-%m}/CLOSING"] = recorded
    for target, recorded in late.items():
        event = require_audit(findings, audit, "RECORD_LATE_READING", target, recorded)
        findings.check("late capture reason", event and bool(event["reason"]), target)
    findings.check("late-entry demonstration present", len(late) == 1, len(late))
    return baselines, closes


def verify_tariffs(tables, findings, audit):
    versions = sorted(tables["tariff_versions"], key=lambda row: row["effective_month"])
    all_slabs = grouped(tables["tariff_slabs"], "tariff_version_id")
    for version in versions:
        version_id = version["tariff_version_id"]
        effective = version["effective_month"]
        published = local_instant(version["published_at"])
        slabs = sorted(all_slabs[version_id], key=lambda row: row["slab_no"])
        actual = (scaled(version["configured_fixed_inr"], 100),
                  tuple(scaled(slab["rate_inr_per_kwh"], 10_000) for slab in slabs))
        findings.check("published tariff rates, chronology and ordered contiguous bands",
                       actual == EXPECTED_TARIFFS.get(effective) and published.date().isoformat() < effective
                       and published <= AS_OF and [slab["slab_no"] for slab in slabs] == [1, 2, 3, 4]
                       and [(scaled(s["lower_kwh"], 1000), None if s["upper_kwh"] is None else scaled(s["upper_kwh"], 1000))
                            for s in slabs] == [(0, 100000), (100000, 200000), (200000, 300000), (300000, None)],
                       version["version_ref"])
        require_audit(findings, audit, "PUBLISH_TARIFF", version["version_ref"], published)
        all_slabs[version_id] = slabs
    findings.check("successor publication order and complete tariff periods",
                   [row["effective_month"] for row in versions] == list(EXPECTED_TARIFFS)
                   and versions[0]["published_at"] < versions[1]["published_at"], "published versions")
    return versions, all_slabs


def verify_billing(tables, findings, meters, audit, baselines, closes, versions, slabs):
    usage = {}
    issue = {}
    expected_charges = {}
    samples = {}
    items = grouped(tables["bill_items"], "bill_id")
    bills = indexed(tables["bills"], "bill_id")
    for bill_id, bill in bills.items():
        month = bill["billing_month"]
        meter = bill["meter_id"]
        bill_ref = bill["bill_ref"]
        meter_info = meters[meter]
        closing = closes[meter, month]
        slot = date.fromisoformat(month)
        previous_month = (slot - timedelta(days=1)).replace(day=1).isoformat()
        opening = baselines[meter] if month == meter_info["commissioned_from"] else closes[meter, previous_month]
        issue_event = require_audit(findings, audit, "ISSUE_BILL", bill_ref)
        issued = local_instant(issue_event["occurred_at"])
        issue[bill_id] = issued
        due = date.fromisoformat(bill["due_date"])
        tariff = max((row for row in versions if row["effective_month"] <= month),
                     key=lambda row: row["effective_month"])
        closing_date = slot.replace(day=monthrange(slot.year, slot.month)[1])
        findings.check("eligible billing period, pinned reading roles, historical tariff and due date",
                       bill["opening_reading_id"] == opening["reading_id"] and bill["closing_reading_id"] == closing["reading_id"]
                       and bill["tariff_version_id"] == tariff["tariff_version_id"]
                       and slot >= date.fromisoformat(meter_info["commissioned_from"])
                       and (meter_info["retired_on"] is None or closing_date < date.fromisoformat(meter_info["retired_on"]))
                       and closing_date < issued.date() and issued <= AS_OF
                       and max(local_instant(opening["recorded_at"]), local_instant(closing["recorded_at"]),
                               local_instant(tariff["published_at"])) <= issued
                       and due == issued.date() + timedelta(days=15), bill_ref)
        usage[bill_id] = scaled(closing["cumulative_kwh"], 1000) - scaled(opening["cumulative_kwh"], 1000)
        remaining = usage[bill_id]
        expected_lines = [(1, None, scaled(tariff["configured_fixed_inr"], 100))]
        for band in slabs[tariff["tariff_version_id"]]:
            if remaining <= 0:
                break
            width = remaining if band["upper_kwh"] is None else (
                scaled(band["upper_kwh"], 1000) - scaled(band["lower_kwh"], 1000))
            allocation = min(remaining, width)
            remaining -= allocation
            # kWh in thousandths, rate in ten-thousandths of INR, result in paise.
            paise = (allocation * scaled(band["rate_inr_per_kwh"], 10000) + 50_000) // 100_000
            expected_lines.append((len(expected_lines) + 1, band["slab_id"], paise))
        actual_lines = [(row["line_no"], row["slab_id"], scaled(row["posted_line_inr"], 100))
                        for row in sorted(items[bill_id], key=lambda row: row["line_no"])]
        expected_total = sum(line[2] for line in expected_lines)
        expected_charges[bill_id] = expected_total
        findings.check("integer-paise recomputation of every bill item", remaining == 0 and actual_lines == expected_lines, bill_ref)
        findings.check("exact bill total and posted item sum", scaled(bill["posted_total_inr"], 100) == expected_total
                       == sum(line[2] for line in actual_lines), bill_ref)
        if month == "2026-10-01":
            samples[usage[bill_id]] = expected_total
    for kwh, paise in BASELINE_EXAMPLES.items():
        findings.check("approved academic tariff examples", samples.get(kwh) == paise, f"{Decimal(kwh) / 1000:g} kWh")
    findings.check("exact billing cohort",
                   Counter(bill["billing_month"] for bill in bills.values()) == {month: len(meters) for month in EXPECTED_TARIFFS}
                   and len({(bill["meter_id"], bill["billing_month"]) for bill in bills.values()}) == 2 * len(meters),
                   "one bill per meter and month")
    return bills, usage, issue, expected_charges, samples


def verify_payments(tables, findings, accounts, meters, bills, issue, charges, audit):
    by_bill = grouped(tables["payments"], "bill_id")
    distributions = Counter()
    totals = Counter()
    tokens = set()
    for bid, bill in bills.items():
        paid = 0
        payments = sorted(by_bill[bid], key=lambda row: (row["posted_at"], row["payment_id"]))
        due = date.fromisoformat(bill["due_date"])
        for row in payments:
            when = local_instant(row["posted_at"])
            account = accounts[row["initiator_account_id"]]
            actor = account["account_id"]
            amount = scaled(row["posted_inr"], 100)
            key = actor, row["request_token"]
            owner = meters[bill["meter_id"]]["consumer_id"]
            findings.check("payment cap, chronology and authorized actor",
                           0 < amount <= charges[bid] - paid and issue[bid] < when <= AS_OF
                           and account["access_state"] == "ENABLED" and account["consumer_id"] in (None, owner), row["payment_ref"])
            findings.check("account-scoped request tokens and receipts",
                           key not in tokens and row["request_token"] is not None
                           and row["payment_ref"].startswith("PAY-D4-") and row["receipt_ref"].startswith("RCPT-D4-"),
                           row["payment_ref"])
            tokens.add(key)
            paid += amount
            totals["late" if when.date() > due else "on_time"] += 1
            require_audit(findings, audit, "POST_PAYMENT", row["payment_ref"], when, actor)
        balance = charges[bid] - paid
        status = "PAID" if balance == 0 else "UNPAID" if paid == 0 else "PARTIALLY_PAID"
        overdue = balance > 0 and AS_OF.date() > due
        distributions[bill["billing_month"], status, overdue] += 1
        totals["multiple_bills"] += len(payments) > 1
        totals["paid_paise"] += paid
        totals["billed_paise"] += charges[bid]
        totals["outstanding_paise"] += balance
        totals["overdue_bills"] += overdue
        totals["not_due_open_bills"] += balance > 0 and not overdue
        findings.check("nonnegative derived balances", balance >= 0, bill["bill_ref"])
    findings.check("payment demonstration coverage",
                   all(totals[key] for key in ("late", "on_time", "multiple_bills", "overdue_bills", "not_due_open_bills"))
                   and {key[1] for key in distributions} == {"PAID", "UNPAID", "PARTIALLY_PAID"}, totals)
    return distributions, totals


def verify_complaints(tables, findings, consumers, meters, accounts, bills, issue, audit):
    events = grouped(tables["complaint_events"], "complaint_id")
    transitions = {("OPEN", "IN_PROGRESS"), ("IN_PROGRESS", "RESOLVED"),
                   ("RESOLVED", "CLOSED"), ("RESOLVED", "IN_PROGRESS")}
    paths = Counter()
    latest = Counter()
    unresolved_by_path = Counter()
    unresolved_owners = set()
    reopen = Counter()
    for case in tables["complaints"]:
        ref = case["complaint_ref"]
        consumer, bill, meter = (case[name] for name in ("general_consumer_id", "context_bill_id", "context_meter_id"))
        findings.check("exactly one approved complaint subject path",
                       sum(value is not None for value in (consumer, bill, meter)) == 1, ref)
        if bill is not None:
            owner, path = meters[bills[bill]["meter_id"]]["consumer_id"], "bill"
        elif meter is not None:
            owner, path = meters[meter]["consumer_id"], "meter"
        else:
            owner, path = consumer, "general"
        paths[path] += 1
        prior_state = prior_instant = None
        history = sorted(events[case["complaint_id"]], key=lambda event: event["event_seq"])
        findings.check("complaint has initial OPEN event", bool(history) and history[0]["new_status"] == "OPEN", ref)
        for number, event in enumerate(history, 1):
            actor = accounts[event["actor_account_id"]]
            actor_owner = actor["consumer_id"]
            when = local_instant(event["event_at"])
            state = event["new_status"]
            edge = prior_state, state
            is_reopening = edge == ("RESOLVED", "IN_PROGRESS")
            is_owner_or_admin = actor_owner in (None, owner)
            valid_actor = is_owner_or_admin if number == 1 or is_reopening else actor_owner is None
            findings.check("complaint chronology, authorized transitions and note rules",
                           event["event_seq"] == number and when <= AS_OF and valid_actor and actor["access_state"] == "ENABLED"
                           and (prior_instant is None or prior_instant <= when)
                           and (edge in transitions or number == 1 and state == "OPEN")
                           and (number != 1 or consumers[owner]["operational_state"] == "ACTIVE")
                           and (bill is None or issue[bill] < when)
                           and (meter is None or date.fromisoformat(meters[meter]["commissioned_from"]) <= when.date())
                           and (state != "RESOLVED" or event["event_note"] and event["note_visibility"] == "CONSUMER")
                           and (not is_reopening or event["event_note"] and event["note_visibility"] in {"CONSUMER", "INTERNAL"}),
                           f"{ref}/{number}")
            if number == 1 or is_reopening:
                action = "REOPEN_COMPLAINT" if is_reopening else "OPEN_COMPLAINT"
                require_audit(findings, audit, action, ref, when, actor["account_id"])
            if is_reopening:
                reopen["admin" if actor_owner is None else "owner"] += 1
            prior_state, prior_instant = state, when
        latest[prior_state] += 1
        if prior_state in {"OPEN", "IN_PROGRESS"}:
            unresolved_owners.add(owner)
            unresolved_by_path[path] += 1
    findings.check("complaint demonstration coverage",
                   paths == {"bill": 6, "meter": 6, "general": 6} and set(latest) == {"OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"}
                   and reopen == {"owner": 1, "admin": 1} and len(unresolved_by_path) == 3, paths)
    return paths, latest, reopen, unresolved_owners, unresolved_by_path


def require_audit(findings, audit, action, ref, when=None, actor=None):
    event = audit.get((action, ref))
    findings.check("audit event provenance", event is not None
                   and (when is None or local_instant(event["occurred_at"]) == when)
                   and (actor is None or event["actor_account_id"] == actor), f"{action}/{ref}")
    return event


def verify_audit(tables, findings, accounts):
    lookup = {}
    for row in tables["audit_events"]:
        action = row["action_code"]
        target = row["target_ref"]
        actor = accounts[row["actor_account_id"]]
        admin_only = action not in {"REDEEM_INVITATION", "POST_PAYMENT", "OPEN_COMPLAINT", "REOPEN_COMPLAINT"}
        findings.check("approved audit action types, chronology and safe narrative",
                       (action, target) not in lookup and SCOPE.get(action) == row["target_kind"]
                       and local_instant(row["occurred_at"]) <= AS_OF and actor["access_state"] == "ENABLED"
                       and (not admin_only or actor["consumer_id"] is None)
                       and bool(row["safe_change_summary"])
                       and not re.search(r"password|credential|d4-attempt|session token", row["safe_change_summary"], re.I),
                       row["audit_ref"])
        lookup[action, target] = row
    for inv in tables["enrollment_invitations"]:
        require_audit(findings, lookup, "ISSUE_INVITATION", inv["invitation_ref"],
                      local_instant(inv["issued_at"]), inv["issuer_account_id"])
        if inv["redeemed_at"]:
            require_audit(findings, lookup, "REDEEM_INVITATION", inv["invitation_ref"],
                          local_instant(inv["redeemed_at"]), inv["consumer_id"] + 2)
        if inv["revoked_at"]:
            require_audit(findings, lookup, "REVOKE_INVITATION", inv["invitation_ref"],
                          local_instant(inv["revoked_at"]), inv["issuer_account_id"])
    return lookup


def verify(mode, data):
    tables, counts, fingerprint, hashes, session = data
    findings = Findings()
    print(f"SCHEMA\t{mode}\t{session[0]}\t{session[1]}\t{session[2]}\tUTC\tFK checks {session[4]}")
    for table, count in counts.items():
        print(f"TABLE\t{table}\t{count}\t{hashes[table].hexdigest()}")
        findings.check("exact relation counts", count == EXPECTED_COUNTS[table], table)
    print(f"TOTAL\t{sum(counts.values())}\t{fingerprint}")

    for fk, (child, field, parent, key, _) in FKS.items():
        valid_keys = {row[key] for row in tables[parent]}
        orphans = [row[field] for row in tables[child] if row[field] is not None and row[field] not in valid_keys]
        findings.check("21 FK paths without orphans", not orphans, fk)
    if any(findings.errors.values()):
        findings.report()

    consumers = indexed(tables["consumers"], "consumer_id")
    accounts = indexed(tables["user_accounts"], "account_id")
    meters = indexed(tables["meters"], "meter_id")
    invitation_counts = verify_enrollment(tables, findings, consumers, accounts)
    audit = verify_audit(tables, findings, accounts)
    baselines, closes = verify_meters(tables, findings, meters, audit)
    tariffs, slabs = verify_tariffs(tables, findings, audit)
    bills, usage, issue, charges, examples = verify_billing(tables, findings, meters, audit, baselines, closes, tariffs, slabs)
    statuses, payment_stats = verify_payments(tables, findings, accounts, meters, bills, issue, charges, audit)
    paths, latest, reopen, unresolved, contexts = verify_complaints(tables, findings, consumers, meters, accounts, bills, issue, audit)

    nov_usage = {bid: amount for bid, amount in usage.items() if bills[bid]["billing_month"] == "2026-11-01"}
    count, total = len(nov_usage), sum(nov_usage.values())
    above = sum(amount * count > total for amount in nov_usage.values())
    equal = sum(amount * count == total for amount in nov_usage.values())
    per_owner = Counter()
    meter_counts = Counter()
    for bid, value in nov_usage.items():
        owner = meters[bills[bid]["meter_id"]]["consumer_id"]
        per_owner[owner] += value
        meter_counts[owner] += 1
    high = [cid for cid, value in per_owner.items() if value > 300000]
    findings.check("Q01-Q03 reference available", all(row["consumer_ref"] != CRUD_REF for row in consumers.values()), CRUD_REF)
    findings.check("Q06 above, equal and below same cohort average", 0 < above and 0 < equal and above + equal < count, "November")
    findings.check("Q07 unresolved owners across context branches with deduplication",
                   0 < len(unresolved) < sum(contexts.values()) and len(contexts) == 3, unresolved)
    findings.check("Q08 multi-meter qualification and exact threshold exclusion",
                   1 in high and meter_counts[1] > 1 and per_owner[2] == 300000 and 2 not in high, high)

    for key, dist in (("INVITATION", invitation_counts), ("PAYMENT", payment_stats), ("COMPLAINT_PATH", paths),
                      ("COMPLAINT_LATEST", latest), ("REOPENED_BY", reopen)):
        for tag, qty in sorted(dist.items()):
            print(f"{key}\t{tag}\t{qty}")
    for (month, state, overdue), qty in sorted(statuses.items()):
        print(f"BILL_STATUS\t{month}\t{state}\t{'OVERDUE' if overdue else 'NOT_OVERDUE'}\t{qty}")
    for milli_kwh in BASELINE_EXAMPLES:
        print(f"BASELINE_TARIFF\t{Decimal(milli_kwh) / 1000:.3f}\t{Decimal(examples[milli_kwh]) / 100:.2f}")
    print(f"CONSUMPTION\tmin_kWh={Decimal(min(usage.values())) / 1000:.3f}\tmax_kWh={Decimal(max(usage.values())) / 1000:.3f}")
    print(f"QUERY_FIXTURE\tQ06\tNovember cohort={count}\taverage_kWh={Decimal(total) / (count * 1000):.3f}\tabove={above}\tequal={equal}")
    print(f"QUERY_FIXTURE\tQ07\tunique_unresolved_owners={len(unresolved)}\tunresolved_cases={sum(contexts.values())}")
    print(f"QUERY_FIXTURE\tQ08\tqualifying_owners={len(high)}\tCV-D4-001_kWh={Decimal(per_owner[1])/1000:.3f}\tCV-D4-002_kWh=300.000")
    findings.report()


def assert_empty(mode):
    metadata = mysql(mode, (ROOT / "database/verification/verify_schema.sql").read_text())
    if metadata != D2_METADATA.read_text():
        raise SystemExit(f"{mode} metadata differs from the verified D2 schema.")
    count_query = " UNION ALL ".join(f"SELECT '{table}', COUNT(*) FROM {table}" for table in DICTIONARY)
    session_line, *count_lines = mysql(mode, SESSION_SQL + count_query + ";").splitlines()
    session = json.loads(session_line.split("\t", 1)[1])
    validate_session(mode, session)
    counts = {table: int(count) for table, count in (line.split("\t") for line in count_lines)}
    print(f"PRELOAD\t{mode}\t{session[0]}\t{session[1]}\t{session[2]}\t"
          + "\t".join(f"{table}={n}" for table, n in counts.items()))
    if set(counts) != set(DICTIONARY) or any(counts.values()):
        raise SystemExit(f"{mode} target is nonempty. Refusing to load or alter existing fixtures.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("load-test", "load-dev", "verify"))
    args = parser.parse_args()
    source = SEED.read_text()
    print(f"SEED_SHA256\t{sha256(SEED.read_bytes()).hexdigest()}\tAS_OF\t{AS_OF.isoformat()}")
    if args.action == "load-test":
        assert_empty("test")
        body, commit = source.rsplit("COMMIT;", 1)
        if commit.strip():
            raise SystemExit("Expected COMMIT as the final statement.")
        verify("test-rehearsal", collect("test", body))
        if any(collect("test")[1].values()):
            raise SystemExit("The rehearsal did not roll back; refusing to proceed.")
        print("ROLLBACK\ttest-rehearsal\tall 13 tables empty")
        mysql("test", source)
        verify("test", collect("test"))
    elif args.action == "load-dev":
        test = collect("test")
        verify("test", test)
        assert_empty("dev")
        mysql("dev", source)
        development = collect("dev")
        verify("dev", development)
        if test[2] != development[2]:
            raise SystemExit("Test and development content differ.")
        print(f"PARITY\tMATCH\t{test[2]}")
    else:
        test, development = collect("test"), collect("dev")
        verify("test", test)
        verify("dev", development)
        if test[2] != development[2]:
            raise SystemExit("Test and development content differ.")
        print(f"PARITY\tMATCH\t{test[2]}")


if __name__ == "__main__":
    main()
