# V2 physical keys and constraints

The finalized singular names match R2. Every FK uses immediate restrictive NO ACTION on delete and update. The 13 physical unique indexes implement 13 unconditional candidate keys, including seven PKs and six alternate keys. Four additional nonunique indexes cover child FK lookups. [Initial migration](../../database/migrations/001_initial_schema.sql)

| Table | PK | Alternate keys | Additional FK-support indexes |
| --- | --- | --- | --- |
| consumer | consumer_id | consumer_ref | — |
| meter | meter_id | meter_number | consumer_id |
| meter_reading | (meter_id, reading_month) | — | Owner FK uses the PK prefix |
| tariff | tariff_id | (effective_month, lower_kwh) | — |
| bill | bill_id | (meter_id, opening_month), (meter_id, closing_month) | The alternate indexes cover both reading FKs and the meter prefix |
| payment | payment_id | receipt_ref | bill_id |
| complaint | complaint_id | — | general_consumer_id, bill_id |

| R2 edge | Child | Referenced PK | SQL constraint |
| --- | --- | --- | --- |
| F1 | meter(consumer_id) | consumer(consumer_id) | fk_meter_consumer |
| F2 | meter_reading(meter_id) | meter(meter_id) | fk_reading_meter |
| F3 | bill(meter_id) | meter(meter_id) | fk_bill_meter |
| F4 | bill(meter_id, opening_month) | meter_reading(meter_id, reading_month) | fk_bill_opening |
| F5 | bill(meter_id, closing_month) | meter_reading(meter_id, reading_month) | fk_bill_closing |
| F6 | payment(bill_id) | bill(bill_id) | fk_payment_bill |
| F7 | complaint(general_consumer_id) | consumer(consumer_id) | fk_complaint_consumer |
| F8 | complaint(bill_id) | bill(bill_id) | fk_complaint_bill |

The weak reading key combines the owner with the monthly partial key. SQL stores the derived closing month with `DATE_ADD(opening_month, INTERVAL 1 MONTH)`. Both reading FKs share the meter ID. Each observation can appear once per bill role. Tariff applicability is derived using the bill opening month. A bill-linked complaint derives the consumer through the meter.

| Relation | Named CHECK predicates |
| --- | --- |
| consumer | Nonblank reference, name, phone and address. Optional email is nonblank when entered. Active or inactive status. |
| meter | Nonblank meter number. Active or retired status. |
| meter_reading | First-of-month observation date and nonnegative register. |
| tariff | First-of-month effective date, nonnegative lower kWh and positive rate. |
| bill | Due date follows issue date. Nonnegative posted amount. |
| payment | Nonblank receipt, positive amount and allowed method. |
| complaint | One filing context, nonblank subject and description, allowed status and consistent resolution timestamp/note. |

[Data dictionary](DATA_DICTIONARY.md) · [Enforcement matrix](CONSTRAINT_ENFORCEMENT_MATRIX.md)
