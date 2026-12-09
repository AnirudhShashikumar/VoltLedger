# V2 guarded billing operations

Call each write procedure using a clean autocommit connection with FK and unique checks enabled. Each procedure owns a short READ COMMITTED transaction and rolls back its own failed work. DATE arguments use the Asia/Kolkata calendar. Explicit posting timestamps are UTC. [Guarded SQL](../../database/migrations/002_guarded_operations.sql)

| Procedure | Contract |
| --- | --- |
| `record_reading(meter_id, reading_month, kwh_text, correct)` | Accepts exact kWh with up to three decimal places. Boolean 0 inserts and 1 corrects an existing unbilled observation while preserving its entry time. |
| `publish_tariff(effective_month, breakpoints_json)` | Atomically adds one schedule. Pass an array of objects with decimal lower_kwh and rate_inr_per_kwh values, preferably exact strings. Distinct breakpoints start at zero. Positive rates are nondecreasing and include an increase. The month must follow the latest published tariff and posted bill month. |
| `issue_bill(meter_id, opening_month, issued_on, due_on)` | Prices two exact adjacent boundary observations. A NULL due date suggests issue plus 15 days. Returns bill ID, historical tariff month, usage and posted amount. A duplicate meter-month is rejected. |
| `post_payment(bill_id, receipt_ref, amount_text, method, posted_at)` | Accepts exact INR with up to two decimal places and uses current UTC if posting time is NULL. An identical receipt replay returns the original payment and current balance. Conflicting reuse and overpayment fail. Returns the payment ID, replay flag, collected total, balance and status. |
| `file_complaint(consumer_id, contextual_bill_id, subject, description)` | NULL bill ID creates a general complaint. Otherwise the procedure verifies the supplied consumer owns the bill's meter and stores the bill context. |
| `transition_complaint(complaint_id, expected_status, new_status, resolution_note)` | Allows OPEN to IN_PROGRESS or RESOLVED, and IN_PROGRESS to RESOLVED. It sets the UTC time and resolution note atomically. |

The read-only `assert_tariff_schedule` helper validates a complete schedule for both publisher and issuer. `LEAD(lower_kwh)` supplies each exclusive upper breakpoint. The last band is open-ended. The charge is `SUM(ROUND(quantity * rate_inr_per_kwh, 2))` over the allocations. The allocated quantities must sum to the difference between the two readings. The stored bill amount is authoritative. No fixed charge applies.

Publication and issue acquire a shared schema-specific named lock before transaction and row locks. Issue then locks the meter. Reading writes lock only their meter. Payment posting locks the bill before reading existing payments, and complaint transitions lock the target complaint. The named lock has an eight-second wait and releases explicitly on both success and exception. R3 payment totals are current settlement values. Explicit as-of reporting belongs to R5. [MySQL named locks](https://dev.mysql.com/doc/refman/8.4/en/locking-functions.html)

The academic tariff uses INR 3.00, 4.50, 6.00, and 7.50 over breakpoints at 0, 100, 200 and 300 kWh. The twelve SL cases record the nine approved examples and fractional rounding tests. [R3 verification](../evidence/R3_IMPLEMENTATION_VERIFICATION.md)
