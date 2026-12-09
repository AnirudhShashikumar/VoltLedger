#!/usr/bin/env python3
"""Render the deterministic VoltLedger V2 R4 fixture to standard output."""

from datetime import date, datetime, time, timedelta
from decimal import Decimal
import sys


MONTHS = (date(2026, 9, 1), date(2026, 10, 1), date(2026, 11, 1), date(2026, 12, 1))
LATER_TARIFF = date(2027, 1, 1)
REFERENCE_DATE = date(2026, 12, 9)
LAST_EVENT = REFERENCE_DATE - timedelta(days=1)
ZONE_OFFSET = timedelta(hours=5, minutes=30)
BREAKPOINTS = (0, 100_000, 200_000, 300_000)
# INR per kWh in ten-thousandths of a rupee.
RATES = (
    (30_000, 45_000, 60_000, 75_000),
    (31_000, 46_500, 62_000, 77_500),
    (32_000, 48_000, 64_000, 80_000),
    (33_500, 50_000, 65_500, 82_000),
)
OWNERS = (*range(1, 18), 1, 3, 4, 7, 9, 12, 15)
NAMES = (
    "Asha Varen", "Mira Talek", "Nikhil Anveth", "Indu Senavir", "Arun Nivale",
    "Leela Oravin", "Ravi Mahrel", "Farah Venari", "Devika Rahven", "Sanjay Elorin",
    "Nila Varnek", "Kiran Tevani", "Isha Kelvan", "Aman Iveril",
    "Cedar Sample Workshop", "Blue Kite Sample Library", "Orchid Sample Tailoring",
    "Horizon Sample Reading Room",
)
# Thousandths of a kWh. September deliberately covers the original academic examples.
USAGE = (
    (0, 50000, 100000, 150000, 200000, 250000, 300000, 350000, 400000, 5,
     100010, 20750, 620125, 251749, 84875, 165833, 442875, 42005, 260117, 115900,
     0, 303330, 500125, 75500),
    (183125, 72050, 153000, 232150, 205750, 0, 131120, 394200, 510300, 26825,
     94250, 80000, 644125, 278610, 180149, 51250, 465075, 203135, 176110, 219450,
     93135, 345115, 109995, 0),
    (275250, 85315, 250750, 228375, 187000, 65375, 168500, 401500, 565500, 0,
     95775, 155250, 645125, 299875, 207125, 72250, 373750, 260125, 148500, 326125,
     129710, 191235, 0, 225600),
)


def fixed(value, places):
    return Decimal(value).scaleb(-places)


def utc(day, hour, minute=0):
    return datetime.combine(day, time(hour, minute)) - ZONE_OFFSET


def price_paise(used_milli, rates):
    """Apply each band in integer milli-kWh and ten-thousandths of INR."""
    paise = 0
    for index, (lower, rate) in enumerate(zip(BREAKPOINTS, rates)):
        upper = BREAKPOINTS[index + 1] if index + 1 < len(BREAKPOINTS) else used_milli
        width = max(0, min(used_milli, upper) - lower)
        paise += (width * rate + 50_000) // 100_000
    return paise


def bill_id(period, meter):
    return period * len(OWNERS) + meter


def tariff_rows(period):
    month = (*MONTHS[:3], LATER_TARIFF)[period]
    return [
        (4 * period + i, month, fixed(lower, 3), fixed(rate, 4))
        for i, (lower, rate) in enumerate(zip(BREAKPOINTS, RATES[period]), 1)
    ]


def payment_rows(bills):
    rows = []
    methods = ("UPI", "BANK_TRANSFER", "CASH")

    def add(bill, paise, day, period, position):
        sequence = len(rows) + 1
        rows.append((sequence, bill[0], f"VL-R4-R{sequence:03d}", fixed(paise, 2),
                     utc(day, 9 + (position + period) % 8, period * 11 + position % 7),
                     methods[(period + position) % len(methods)]))

    for period in range(3):
        eligible = [bill for bill in bills if bill[2] == MONTHS[period] and bill[5] >= Decimal("1")]
        rotation = period * 5
        selected = (eligible[rotation:] + eligible[:rotation])[:16]
        for position, bill in enumerate(selected):
            _, meter, _, issued, due, amount = bill
            paise = int(amount * 100)
            if position >= 14:
                first_day = issued + timedelta(days=1)
                second_day = min(LAST_EVENT, max(first_day + timedelta(days=2), due + timedelta(days=1)))
                first_amount = paise // 3
                add(bill, first_amount, first_day, period, position)
                second_amount = paise - first_amount if position == 14 else paise // 4
                add(bill, second_amount, second_day, period, position + 1)
                continue

            delay = 1 + (meter * 3 + position * 2 + period) % 9
            on_time = min(due, LAST_EVENT, issued + timedelta(days=delay))
            late = due + timedelta(days=1 + (position + period) % 5)
            day = late if position % 4 == 2 and late <= LAST_EVENT else on_time
            payment = paise if position < 8 else paise * (35 + (position % 3) * 10) // 100
            add(bill, payment, day, period, position)
    return rows


def complaint_rows(bills):
    # Subject, description, assigned consumer or (period, meter), state, resolution note.
    cases = (
        ("Contact delivery", "Printed statements still arrive at the service address.", 1, "OPEN", None),
        ("Register display", "The display fades in the evening and is difficult to read.", 3, "IN_PROGRESS", None),
        ("Basement cabinet", "Confirm the safe inspection process for a shared meter cabinet.", 6, "RESOLVED",
         "Explained the supervised cabinet inspection process."),
        ("Voltage variation", "Lights flicker when workshop equipment starts.", 9, "OPEN", None),
        ("Mailing address", "The consumer requested a record check before moving premises.", 12, "RESOLVED",
         "Confirmed the recorded postal address with the consumer."),
        ("Readout access", "The meter is hard to reach during scheduled readings.", 14, "IN_PROGRESS", None),
        ("Register summary", "Requested an explanation of the cumulative register.", 1, "RESOLVED",
         "Explained monthly boundaries and cumulative kWh."),
        ("Connection enquiry", "Requested information about a first meter installation.", 18, "OPEN", None),
        ("Seasonal usage", "Requested help comparing usage at two service points.", 7, "IN_PROGRESS", None),
        ("Meter number", "Asked which meter number belongs on maintenance forms.", 15, "RESOLVED",
         "Provided the registered meter reference."),
        ("Zero-charge statement", "Requested confirmation that equal readings produce no charge.", (0, 1),
         "RESOLVED", "Matched equal readings and confirmed the zero balance."),
        ("Usage increase", "Requested a review of the opening and closing observations.", (1, 7), "OPEN", None),
        ("Settlement receipt", "Requested confirmation of an instalment receipt.", (0, 2), "RESOLVED",
         "Checked the recorded receipt against the statement."),
        ("Tariff breakdown", "Asked for the use allocated to each progressive band.", (2, 18), "IN_PROGRESS", None),
        ("High workshop use", "Asked for help understanding the highest consumption band.", (1, 13), "OPEN", None),
        ("Partial settlement", "Requested the current balance after a part payment.", (0, 10), "IN_PROGRESS", None),
        ("Rounding question", "Asked how fractional kWh charges are rounded.", (0, 11), "RESOLVED",
         "Confirmed that each slab is rounded to paise before summing."),
        ("Due date check", "Requested confirmation of the payment deadline on this bill.", (2, 5), "OPEN", None),
        ("Reading provenance", "Requested a check of the two boundary readings used on the bill.", (1, 12),
         "RESOLVED", "Matched both monthly observations to the meter."),
        ("Balance clarification", "Asked whether the statement shows an outstanding balance.", (2, 22),
         "IN_PROGRESS", None),
    )
    rows = []
    for sequence, (subject, text, context, state, note) in enumerate(cases, 1):
        if isinstance(context, tuple):
            bill = bill_id(*context)
            consumer = None
            opened = bills[bill - 1][3] + timedelta(days=1 + sequence % 2)
        else:
            bill = None
            consumer = context
            opened = date(2026, 10, 6) + timedelta(days=sequence * 5)
        resolved = utc(opened + timedelta(days=2 + sequence % 3), 14) if note else None
        rows.append((sequence, consumer, bill, subject, text, utc(opened, 10, sequence), state, resolved, note))
    return rows


def fixture():
    consumers = [
        (i, f"VL-R4-C{i:03d}", name, f"DEMO-PHONE-{i:03d}", f"consumer{i:02d}@voltledger.example.invalid",
         f"Sample Block {chr(65 + (i - 1) % 6)}, Fictional Service Ward {i:02d}, Bengaluru",
         "INACTIVE" if i == 18 else "ACTIVE")
        for i, name in enumerate(NAMES, 1)
    ]
    meters = [
        (i, owner, f"VL-R4-M{i:03d}", date(2026, 8, 5 + i % 23), "RETIRED" if i == 24 else "ACTIVE")
        for i, owner in enumerate(OWNERS, 1)
    ]
    readings = []
    for i in range(1, len(meters) + 1):
        cumulative = 850_000 + i * 137_500 + i % 7
        for boundary, observed in enumerate(MONTHS):
            if boundary:
                cumulative += USAGE[boundary - 1][i - 1]
            readings.append((i, observed, fixed(cumulative, 3), utc(observed, 8 + i % 4, i % 60)))

    bills = []
    for period, billed in enumerate(MONTHS[:3]):
        for i, used in enumerate(USAGE[period], 1):
            issue = MONTHS[period + 1] + timedelta(days=(i - 1) % 3)
            due = issue + timedelta(days=(5, 7, 12, 15)[(i + period) % 4])
            bills.append((bill_id(period, i), i, billed, issue, due, fixed(price_paise(used, RATES[period]), 2)))

    return [
        ("consumer", "consumer_id consumer_ref full_name contact_phone contact_email postal_address status", consumers),
        ("meter", "meter_id consumer_id meter_number installed_on status", meters),
        ("meter_reading", "meter_id reading_month cumulative_kwh recorded_at", readings),
        ("bill", "bill_id meter_id opening_month issued_on due_on posted_amount_inr", bills),
        ("payment", "payment_id bill_id receipt_ref amount_inr posted_at method", payment_rows(bills)),
        ("complaint", "complaint_id general_consumer_id bill_id subject description opened_at status resolved_at resolution_note", complaint_rows(bills)),
    ]


def literal(value):
    if value is None:
        return "NULL"
    if isinstance(value, datetime):
        return f"'{value.isoformat(sep=' ', timespec='microseconds')}'"
    if isinstance(value, (int, Decimal)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"


def insert(table, columns, rows):
    values = ",\n".join("    (" + ", ".join(map(literal, row)) + ")" for row in rows)
    return f"INSERT INTO {table} ({', '.join(columns.split())}) VALUES\n{values};"


def render():
    tables = fixture()
    tariff_columns = "tariff_id effective_month lower_kwh rate_inr_per_kwh"
    statements = ["""-- VoltLedger V2 R4 canonical academic fixture. All identities are fictional.
-- Run on an empty approved V2 schema with both R3 migrations and stop-on-error enabled.
-- Fixture owner path: one DML transaction, deterministic IDs, and explicit UTC timestamps.
SELECT IF(
    REGEXP_LIKE(DATABASE(), '^voltledger_v2(_(test|replay))?$', 'c')
    AND SUBSTRING_INDEX(CURRENT_USER(), '@', 1) <> 'root'
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()) = 7,
    'R4_TARGET_OK', JSON_EXTRACT('R4 target or integrity settings rejected', '$')
) AS seed_target;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION time_zone = '+00:00';
SET @vl_r4_lock = CONCAT('voltledger.tariff.', LEFT(SHA2(DATABASE(), 256), 46));
SELECT IF(GET_LOCK(@vl_r4_lock, 8) = 1, 'R4_LOCK_OK',
          JSON_EXTRACT('R4 fixture lock is busy', '$')) AS seed_lock;
START TRANSACTION;
SELECT IF(
    NOT EXISTS (SELECT 1 FROM consumer) AND NOT EXISTS (SELECT 1 FROM meter)
    AND NOT EXISTS (SELECT 1 FROM meter_reading) AND NOT EXISTS (SELECT 1 FROM tariff)
    AND NOT EXISTS (SELECT 1 FROM bill) AND NOT EXISTS (SELECT 1 FROM payment)
    AND NOT EXISTS (SELECT 1 FROM complaint),
    'R4_EMPTY_OK', JSON_EXTRACT('R4 fixture requires empty tables', '$')
) AS seed_emptiness;"""]
    for table, columns, rows in tables[:3]:
        statements.append(insert(table, columns, rows))
    # Preserve the publication cutoff in the sequence of historical fixture writes.
    for period, month in enumerate(MONTHS[:3]):
        statements.append(insert("tariff", tariff_columns, tariff_rows(period)))
        statements.append(f"CALL assert_tariff_schedule('{month}');")
        table, columns, rows = tables[3]
        statements.append(insert(table, columns, [row for row in rows if row[2] == month]))

    def snapshot(marker):
        return (f"SELECT '{marker}', b.bill_id, b.opening_month, "
                "(SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) "
                "FROM bill b ORDER BY b.bill_id;")

    statements.append(snapshot("TARIFF_BEFORE"))
    statements.append(f"""SELECT IF(
    DATE '{LATER_TARIFF}' > (SELECT MAX(effective_month) FROM tariff)
    AND DATE '{LATER_TARIFF}' > (SELECT MAX(opening_month) FROM bill),
    'R4_APPEND_OK', JSON_EXTRACT('R4 later tariff cutoff rejected', '$')
) AS append_cutoff;""")
    statements.append(insert("tariff", tariff_columns, tariff_rows(3)))
    statements.append(f"CALL assert_tariff_schedule('{LATER_TARIFF}');")
    statements.append(snapshot("TARIFF_AFTER"))
    statements.extend(insert(table, columns, rows) for table, columns, rows in tables[4:])
    statements.append("COMMIT;\nDO RELEASE_LOCK(@vl_r4_lock);\nSELECT 'R4_SEED_COMMITTED';")
    return "\n\n".join(statements) + "\n"


if __name__ == "__main__":
    sys.stdout.write(render())
