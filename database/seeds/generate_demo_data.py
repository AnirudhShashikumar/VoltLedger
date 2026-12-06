#!/usr/bin/env python3
"""Generate the portable D4 SQL fixture from a fixed, fictional billing cohort."""

import argparse
from calendar import monthrange
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path


OUTPUT = Path(__file__).with_name("001_demo_data.sql")
IST = timezone(timedelta(hours=5, minutes=30))
PAISE = Decimal("0.01")
MONTHS = (date(2026, 10, 1), date(2026, 11, 1))
ISSUE_DATES = (date(2026, 11, 2), date(2026, 12, 2))
TARIFFS = (
    ("TV-D4-OCT", "Academic demo tariff October", "2026-09-24", "100.00", ("3.0000", "4.5000", "6.0000", "7.5000")),
    ("TV-D4-NOV", "Academic demo tariff November", "2026-10-24", "110.00", ("3.2000", "4.8000", "6.2000", "7.8000")),
)
PROFILES = (
    ("Mira Devane", "Jayanagar"), ("Rohan Talre", "JP Nagar"), ("Tanvi Velur", "Yelahanka"),
    ("Ishan Kaveri", "Malleshwaram"), ("Nila Bendre", "Basavanagudi"), ("Sahil Miren", "Banashankari"),
    ("Diya Norle", "Rajajinagar"), ("Arav Deyal", "Hebbal"), ("Kavya Selan", "Vijayanagar"),
    ("Veer Parnav", "Indiranagar"), ("Rhea Tarin", "Kadugodi"), ("Zoya Karve", "Hennur"),
    ("Neel Vadin", "Kengeri"), ("Anvi Daral", "Kalyan Nagar"), ("Rehan Moran", "Banaswadi"),
    ("Ira Malen", "Yelahanka"), ("Nikhil Joren", "Jayanagar"), ("Siya Ravel", "JP Nagar"),
)
OWNERS = (*range(1, 16), 1, 2, 3)
OCT_USAGE = "350 0 100 200 300 301 67.425 682.750 100.010 145 220.450 95 360.525 48 275 95 230 0.005"
NOV_USAGE = "180 0 90 100 200 300 302.500 1138.745 120 0.005 250.125 365.625 455.250 300 95 160 300 145"
# Amount modes are full, third, quarter, or rest. Dates are local November/December days.
PAYMENT_PLANS = (
    {1: ((10, "full"),), 2: ((9, "full"),), 3: ((18, "full"),), 4: ((5, "third"), (20, "rest")),
     5: ((9, "third"),), 6: ((20, "quarter"),), 7: ((8, "third"), (14, "rest")),
     8: ((11, "third"), (25, "quarter")), 9: ((2, "full"),), 10: ((16, "third"),),
     12: ((17, "full"),), 13: ((24, "quarter"),), 15: ((12, "full"),), 16: ((10, "third"),),
     17: ((30, "full"),)},
    {1: ((4, "full"),), 2: ((5, "third"),), 3: ((3, "full"),), 5: ((4, "third"), (5, "rest")),
     6: ((3, "quarter"),), 7: ((5, "full"),), 8: ((4, "quarter"),), 9: ((3, "full"),),
     11: ((5, "third"),), 12: ((5, "full"),), 14: ((4, "third"),), 17: ((3, "quarter"),),
     18: ((5, "full"),)},
)
# Kind, target (bill references use month index and meter), opened on, trace,
# subject, request, resolution, and reason when a resolved case is reopened.
COMPLAINTS = (
    ("BILL", (0, 1), "2026-11-08", "OPRP", "October bill higher than expected",
     "The appliance load increased this month. Please explain the top rate band.",
     "Confirmed 350 kWh and itemized the fixed fee and four energy bands.",
     "Please explain how the final 50 kWh was identified from the closing reading."),
    ("METER", 2, "2026-11-09", "OP", "Meter display blank during inspection",
     "The utility cabinet display went blank during a scheduled inspection.",
     "", ""),
    ("CONSUMER", 3, "2026-11-10", "O", "Reading appointment enquiry",
     "Please confirm how to arrange access to the shared meter cabinet.",
     "", ""),
    ("BILL", (0, 4), "2026-11-11", "OPR", "Two-band charge clarification",
     "Please confirm the allocation at the 200 kWh boundary.",
     "Confirmed that usage exactly at 200 kWh fills only the first two bands.", ""),
    ("METER", 5, "2026-11-12", "OPRC", "Meter display intermittently freezes",
     "The display stopped cycling while the cabinet was open for access.",
     "A site check confirmed the display recovered and the recorded reading stayed intact.", ""),
    ("CONSUMER", 6, "2026-11-22", "OPR", "Simulated receipt availability",
     "Please explain where a receipt for the recent partial payment will appear.",
     "Confirmed that the posted payment has its own receipt and remaining balance.", ""),
    ("BILL", (0, 7), "2026-11-15", "OPRC", "Receipts for two installments",
     "Both installments are successful. Please confirm that they settle the same bill.",
     "Both receipts correspond to distinct postings on this bill and the balance is zero.", ""),
    ("METER", 8, "2026-11-17", "OPRPR", "Suspected cumulative reading discrepancy",
     "The closing value looks high after extended equipment use.",
     "The cumulative register was checked against the recorded month-end display.",
     "Please recheck the same register after the cabinet lighting was restored."),
    ("CONSUMER", 9, "2026-11-19", "OP", "Tariff change information",
     "Please clarify which tariff applies after the November start date.",
     "", ""),
    ("BILL", (1, 10), "2026-12-03", "O", "Fixed charge on fractional usage",
     "The balance looks close to the standing charge. Please confirm the measured use.",
     "", ""),
    ("METER", 11, "2026-11-24", "OPR", "October reading posted a day later",
     "The meter was observed at month-end but appeared in the record in November.",
     "Confirmed October capture and documented the delayed acceptance separately.", ""),
    ("CONSUMER", 12, "2026-11-25", "OP", "General utility cabinet access",
     "Please coordinate the next access window with the building caretaker.",
     "", ""),
    ("BILL", (1, 13), "2026-12-04", "OP", "High November bill review",
     "Please check the high usage and confirm that November rates were applied.",
     "", ""),
    ("METER", 14, "2026-11-27", "OPRC", "Register flicker after power restoration",
     "The meter flashed briefly after supply resumed at the premises.",
     "The register resumed normal operation and no recorded value needed correction.", ""),
    ("CONSUMER", 15, "2026-11-28", "OPR", "Closed-month billing schedule",
     "Please explain why a bill is issued after the month has ended.",
     "Explained the completed-month calculation and 15-calendar-day due period.", ""),
    ("BILL", (0, 16), "2026-11-29", "O", "Second meter bill clarification",
     "Please distinguish this second meter bill from the first meter bill for the same profile.",
     "", ""),
    ("METER", 17, "2026-12-04", "OPRC", "Check serial label on second meter",
     "The cabinet contains two labels. Please confirm which serial tracks this supply.",
     "Confirmed the serial against the retained meter record and its November observation.", ""),
    ("CONSUMER", 17, "2026-12-05", "O", "New service enquiry before enrollment",
     "The prospective consumer asked the service desk about the electricity enrollment process.",
     "", ""),
)
STATUS = {"O": "OPEN", "P": "IN_PROGRESS", "R": "RESOLVED", "C": "CLOSED"}
SCHEMA = {
    "consumers": "consumer_id consumer_ref display_name contact_phone operational_state",
    "user_accounts": "account_id account_ref login_email credential_verifier consumer_id access_state",
    "enrollment_invitations": "invitation_id invitation_ref consumer_id issuer_account_id intended_login_email token_verifier issued_at revoked_at redeemed_at",
    "meters": "meter_id serial_number consumer_id predecessor_meter_id commissioned_from retired_on",
    "meter_readings": "reading_id meter_id slot_month reading_kind cumulative_kwh recorded_at",
    "tariff_versions": "tariff_version_id version_ref version_name effective_month configured_fixed_inr published_at",
    "tariff_slabs": "slab_id tariff_version_id slab_no lower_kwh upper_kwh rate_inr_per_kwh",
    "bills": "bill_id bill_ref meter_id billing_month opening_reading_id closing_reading_id tariff_version_id due_date posted_total_inr",
    "bill_items": "bill_id line_no slab_id posted_line_inr",
    "payments": "payment_id payment_ref receipt_ref bill_id initiator_account_id request_token posted_inr posted_at",
    "complaints": "complaint_id complaint_ref general_consumer_id context_bill_id context_meter_id subject description",
    "complaint_events": "complaint_id event_seq actor_account_id new_status event_at event_note note_visibility",
    "audit_events": "audit_id audit_ref actor_account_id action_code occurred_at target_kind target_ref reason safe_change_summary",
}


def at_local(day, hour, minute=0):
    if isinstance(day, str):
        day = date.fromisoformat(day)
    return datetime.combine(day, time(hour, minute), IST)


def ref(prefix, number):
    return f"{prefix}-D4-{number:03d}"


def email(consumer):
    return f"resident{consumer:02d}@voltledger.example.invalid"


def audit_row(actor, action, when, kind, target, summary, reason=None):
    return actor, action, when, kind, target, reason, summary


def enrollment(rows):
    auditor = []
    for cid, (name, _) in enumerate(PROFILES, 1):
        state = "DEACTIVATED" if cid == 18 else "ACTIVE"
        rows["consumers"].append((cid, ref("CV", cid), name, None, state))
    auditor.append(audit_row(1, "DEACTIVATE_CONSUMER", at_local("2026-12-04", 10), "CONSUMER", ref("CV", 18),
                             "Unused profile made inactive after checking dependencies.",
                             "The prospective consumer withdrew the service enquiry."))

    fixture_verifier = b"VOLTLEDGER-D4-LOGIN-DISABLED"
    for aid in (1, 2):
        rows["user_accounts"].append((aid, ref("AC", aid), f"billing-desk{aid}@voltledger.example.invalid",
                                      fixture_verifier, None, "ENABLED"))

    def invite(iid, cid, issued, redeemed=None, revoked=None, pending=False):
        issuer = 1 + (cid % 2)
        invitation_ref = ref("INV", iid)
        digest = sha256(f"D4 unusable invitation fixture {iid}".encode()).digest() if pending else None
        rows["enrollment_invitations"].append(
            (iid, invitation_ref, cid, issuer, email(cid), digest, issued, revoked, redeemed))
        auditor.append(audit_row(issuer, "ISSUE_INVITATION", issued, "ENROLLMENT_INVITATION", invitation_ref,
                                 f"Invitation issued for {ref('CV', cid)}."))
        if revoked:
            auditor.append(audit_row(issuer, "REVOKE_INVITATION", revoked, "ENROLLMENT_INVITATION", invitation_ref,
                                     "Unused invitation revoked before reissue.", "Service desk cancelled the first grant."))
        if redeemed:
            aid = cid + 2
            rows["user_accounts"].append((aid, ref("AC", aid), email(cid), fixture_verifier, cid, "ENABLED"))
            auditor.append(audit_row(aid, "REDEEM_INVITATION", redeemed, "ENROLLMENT_INVITATION", invitation_ref,
                                     f"Enrollment created {ref('AC', aid)} for {ref('CV', cid)}."))

    for cid in range(1, 16):
        invite(cid, cid, at_local("2026-09-22", 9, cid), redeemed=at_local("2026-09-22", 14, cid))
    invite(16, 4, at_local("2026-09-19", 9))
    invite(17, 5, at_local("2026-09-20", 9), revoked=at_local("2026-09-20", 14))
    invite(18, 16, at_local("2026-12-06", 9), pending=True)
    return auditor


def pricing(rows):
    auditor = []
    schedules = {}
    for vid, ((version_ref, name, publication, fixed, rates), month) in enumerate(zip(TARIFFS, MONTHS), 1):
        published = at_local(publication, 11)
        rows["tariff_versions"].append((vid, version_ref, name, month, Decimal(fixed), published))
        auditor.append(audit_row(1, "PUBLISH_TARIFF", published, "TARIFF_VERSION", version_ref,
                                 f"Four academic rate bands effective {month.isoformat()}."))
        slabs = []
        for offset, rate in enumerate(rates):
            lower = Decimal(offset * 100)
            upper = lower + 100 if offset < 3 else None
            slab = ((vid - 1) * 4 + offset + 1, vid, offset + 1, lower, upper, Decimal(rate))
            rows["tariff_slabs"].append(slab)
            slabs.append(slab)
        schedules[month] = vid, Decimal(fixed), slabs
    return schedules, auditor


def bill_lines(bill_id, consumption, fixed, slabs):
    items = [(bill_id, 1, None, fixed)]
    for slab_id, _, _, lower, upper, rate in slabs:
        covered = min(consumption, upper) if upper is not None else consumption
        allocation = max(Decimal(0), covered - lower)
        if allocation:
            amount = (allocation * rate).quantize(PAISE, rounding=ROUND_HALF_UP)
            items.append((bill_id, len(items) + 1, slab_id, amount))
    return items


def metering_and_bills(rows, schedules):
    auditor = []
    billing = {}
    readings = zip(map(Decimal, OCT_USAGE.split()), map(Decimal, NOV_USAGE.split()))
    for meter_id, (owner, use_by_month) in enumerate(zip(OWNERS, readings), 1):
        serial = ref("MT", meter_id)
        rows["meters"].append((meter_id, serial, owner, None, MONTHS[0], None))
        opening = (meter_id - 1) * 3 + 1
        previous_value = Decimal(1000 + meter_id * 137) + Decimal("0.125")
        commissioned = at_local(MONTHS[0], 9, meter_id)
        rows["meter_readings"].append((opening, meter_id, MONTHS[0], "BASELINE", previous_value, commissioned))
        auditor.append(audit_row(1, "COMMISSION_METER", commissioned, "METER", serial,
                                 "Activated at the billing boundary with its first cumulative baseline."))
        for index, (month, usage, issue_day) in enumerate(zip(MONTHS, use_by_month, ISSUE_DATES)):
            closing = opening + 1
            last_day = month.replace(day=monthrange(month.year, month.month)[1])
            recorded_day = last_day
            if meter_id == 11 and index == 0:
                recorded_day += timedelta(days=1)
            recorded = at_local(recorded_day, 18, meter_id)
            previous_value += usage
            rows["meter_readings"].append((closing, meter_id, month, "CLOSING", previous_value, recorded))
            if recorded_day != last_day:
                auditor.append(audit_row(2, "RECORD_LATE_READING", recorded, "METER_READING", f"{serial}/{month:%Y-%m}/CLOSING",
                                         "October month-end reading kept its original capture slot.",
                                         "The technician submitted the month-end observation the following day."))
            issued = at_local(issue_day, 10, meter_id)
            bill_id = index * len(OWNERS) + meter_id
            tariff_id, fixed, slabs = schedules[month]
            items = bill_lines(bill_id, usage, fixed, slabs)
            total = sum(item[3] for item in items)
            bill_ref = ref("B", bill_id)
            rows["bills"].append((bill_id, bill_ref, meter_id, month, opening, closing, tariff_id,
                                  issue_day + timedelta(days=15), total))
            rows["bill_items"].extend(items)
            auditor.append(audit_row(2, "ISSUE_BILL", issued, "BILL", bill_ref,
                                     f"Pinned both readings and tariff version {tariff_id}; INR {total:.2f} posted."))
            billing[index, meter_id] = bill_id, total
            opening = closing
    rows["bills"].sort()
    rows["bill_items"].sort()
    return billing, auditor


def payments(rows, billing):
    events = []
    for month_index, plans in enumerate(PAYMENT_PLANS):
        for meter, intervals in plans.items():
            bill_id, total = billing[month_index, meter]
            paid = Decimal(0)
            for day, mode in intervals:
                fractions = {"third": total / 3, "quarter": total / 4, "full": total, "rest": total - paid}
                amount = fractions[mode].quantize(PAISE, rounding=ROUND_DOWN)
                actor = 1 if (meter + day) % 5 == 0 else OWNERS[meter - 1] + 2
                when = at_local(ISSUE_DATES[month_index].replace(day=day), 15, meter)
                events.append((when, bill_id, actor, amount))
                paid += amount

    attempts_by_actor = Counter()
    auditor = []
    for pid, (when, bill, actor, amount) in enumerate(sorted(events), 1):
        attempts_by_actor[actor] += 1
        token = f"d4-attempt-{attempts_by_actor[actor]:03d}".encode()
        payment_ref = ref("PAY", pid)
        rows["payments"].append((pid, payment_ref, ref("RCPT", pid), bill, actor, token, amount, when))
        auditor.append(audit_row(actor, "POST_PAYMENT", when, "PAYMENT", payment_ref,
                                 f"Posted INR {amount:.2f} on {ref('B', bill)} and created a simulated receipt."))
    return auditor


def complaints(rows, billing):
    auditor = []
    for case_id, (kind, target, opened, trace, subject, description, resolution, reopen_reason) in enumerate(COMPLAINTS, 1):
        consumer = bill_id = meter_id = None
        if kind == "BILL":
            month, meter = target
            bill_id = billing[month, meter][0]
            owner = OWNERS[meter - 1]
        elif kind == "METER":
            meter_id = target
            owner = OWNERS[meter_id - 1]
        else:
            consumer = owner = target
        case_ref = ref("CMP", case_id)
        place = PROFILES[owner - 1][1]
        rows["complaints"].append((case_id, case_ref, consumer, bill_id, meter_id, subject,
                                   f"{description} Service area: {place}."))
        for sequence, status in enumerate(trace, 1):
            when = at_local(opened, 9) + timedelta(hours=3 * (sequence - 1))
            reopened = status == "P" and trace[sequence - 2] == "R"
            actor = owner + 2 if owner <= 15 and (status == "O" or reopened and case_id == 1) else 2
            note = visibility = None
            if status == "R":
                note, visibility = resolution, "CONSUMER"
            elif reopened:
                note, visibility = reopen_reason, "CONSUMER"
            elif status == "P":
                note, visibility = "Assigned to the academic utility service desk for review.", "INTERNAL"
            rows["complaint_events"].append((case_id, sequence, actor, STATUS[status], when, note, visibility))
            if status == "O" or reopened:
                action = "REOPEN_COMPLAINT" if reopened else "OPEN_COMPLAINT"
                summary = "Case returned to active review." if reopened else f"Opened with {kind.lower()} context."
                auditor.append(audit_row(actor, action, when, "COMPLAINT", case_ref, summary, note))
    return auditor


def dataset():
    rows = {table: [] for table in SCHEMA}
    audit = enrollment(rows)
    tariffs, tariff_audit = pricing(rows)
    billing, bill_audit = metering_and_bills(rows, tariffs)
    audit.extend(tariff_audit)
    audit.extend(bill_audit)
    audit.extend(payments(rows, billing))
    audit.extend(complaints(rows, billing))
    audit.sort(key=lambda entry: (entry[2], entry[1], entry[4]))
    for number, event in enumerate(audit, 1):
        rows["audit_events"].append((number, ref("AUD", number), *event))
    return rows


def sql_literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, bytes):
        return "X'" + value.hex().upper() + "'"
    if isinstance(value, datetime):
        value = value.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")
    if isinstance(value, date):
        value = value.isoformat()
    if isinstance(value, str):
        if "\\" in value:
            raise ValueError("Backslashes in fixture text would require a SQL mode contract.")
        return "'" + value.replace("'", "''") + "'"
    return str(value)


def render(rows):
    parts = [
        "-- VoltLedger D4 portable historical fixture. Generated by generate_demo_data.py.",
        "-- Select the approved empty InnoDB schema first. Use a fail-fast batch client.",
        "-- Reserved D5 consumer reference: CV-D5-CRUD. Evaluation date: 2026-12-06 Asia/Kolkata.",
        "-- Demo account and invitation verifiers are unusable fixtures; no passwords are included.",
        "SET SESSION time_zone = '+00:00';",
        "START TRANSACTION;",
    ]
    for table, fields in SCHEMA.items():
        columns = fields.split()
        if any(len(row) != len(columns) for row in rows[table]):
            raise ValueError(f"Column count mismatch for {table}")
        values = [f"    ({', '.join(map(sql_literal, row))})" for row in rows[table]]
        parts.extend(("", f"INSERT INTO {table} ({', '.join(columns)}) VALUES", ",\n".join(values) + ";"))
    return "\n".join([*parts, "", "COMMIT;", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = dataset()
    source = render(rows)
    if args.check:
        if OUTPUT.read_bytes() != source.encode("utf-8"):
            raise SystemExit("Generated SQL differs from the checked-in fixture.")
    else:
        OUTPUT.write_bytes(source.encode("utf-8"))
    for table, entries in rows.items():
        print(f"{table}\t{len(entries)}")
    print(f"Total\t{sum(map(len, rows.values()))}")


if __name__ == "__main__":
    main()
