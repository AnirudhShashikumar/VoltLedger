-- VoltLedger D7 authentic Workbench capture.
-- Open in one dedicated voltledger_test Workbench connection.
-- Execute individual marked selections in order. Pause for capture after each block.
-- G00 must show voltledger_test@localhost before any mutation.
-- Q01 opens the transaction. Q03 proves the deletion before ROLLBACK.

-- BEGIN CAPTURE BLOCK G00
USE voltledger_test;
SET SESSION time_zone = '+00:00';
SELECT DATABASE() AS capture_schema, CURRENT_USER() AS authenticated_account,
       @@SESSION.foreign_key_checks AS fk_checks, @@SESSION.sql_mode AS sql_mode,
       (SELECT COUNT(*) FROM consumers WHERE consumer_ref = 'CV-D5-CRUD') AS demo_rows,
       (SELECT COUNT(*) FROM payments) AS payment_rows,
       (SELECT COUNT(*) FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payments'
          AND INDEX_NAME = 'ix_payments_posted_at') AS experiment_index_entries;
-- END CAPTURE BLOCK G00

-- BEGIN CAPTURE BLOCK Q01
-- Q01 | Register one synthetic consumer
-- Start Q01-Q03 in a dedicated session. Q03 ends this transaction.
-- Capture ROW_COUNT() on the line immediately after the mutation.
SET @voltledger_d5_consumer_id = NULL;
START TRANSACTION;

INSERT INTO consumers (consumer_ref, display_name, contact_phone)
VALUES ('CV-D5-CRUD', 'Ila Meravan', '+1-202-555-0100');
SET @voltledger_d5_inserted_rows = ROW_COUNT();
SET @voltledger_d5_consumer_id = IF(@voltledger_d5_inserted_rows = 1, LAST_INSERT_ID(), NULL);

-- Supporting verification of the affected row and applied default.
SELECT @voltledger_d5_inserted_rows AS inserted_rows,
       consumer_id, consumer_ref, display_name AS consumer_name, contact_phone, operational_state
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;
-- END CAPTURE BLOCK Q01

-- BEGIN CAPTURE BLOCK Q02
-- Q02 | Update the registered consumer's contact number
-- Continue in the Q01 session. Keep the default state and persisted identity.
SET @voltledger_d5_old_phone = (
    SELECT contact_phone
    FROM consumers
    WHERE consumer_ref = 'CV-D5-CRUD'
      AND consumer_id = @voltledger_d5_consumer_id
);

-- Supporting verification before the change.
SELECT consumer_ref, @voltledger_d5_old_phone AS original_contact_phone
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;

UPDATE consumers
SET contact_phone = '+1-202-555-0101'
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id
  AND contact_phone = '+1-202-555-0100';
SET @voltledger_d5_updated_rows = ROW_COUNT();

-- Supporting verification after the change.
SELECT @voltledger_d5_updated_rows AS updated_rows,
       consumer_id, consumer_ref, display_name AS consumer_name, operational_state,
       @voltledger_d5_old_phone AS previous_contact_phone, contact_phone AS updated_contact_phone
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;
-- END CAPTURE BLOCK Q02

-- BEGIN CAPTURE BLOCK Q03
-- Q03 | Delete the same unused consumer
-- Direct dependency checks cover historical enrollment and all indirect meter-owned data.
-- Supporting verification of eligibility before DELETE.
SELECT c.consumer_ref, c.operational_state,
       (SELECT COUNT(*) FROM user_accounts AS a WHERE a.consumer_id = c.consumer_id) AS account_count,
       (SELECT COUNT(*) FROM enrollment_invitations AS i WHERE i.consumer_id = c.consumer_id) AS invitation_count,
       (SELECT COUNT(*) FROM meters AS m WHERE m.consumer_id = c.consumer_id) AS meter_count,
       (SELECT COUNT(*) FROM complaints AS q WHERE q.general_consumer_id = c.consumer_id) AS direct_complaint_count
FROM consumers AS c
WHERE c.consumer_ref = 'CV-D5-CRUD'
  AND c.consumer_id = @voltledger_d5_consumer_id;

DELETE FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id
  AND operational_state = 'ACTIVE'
  AND NOT EXISTS (SELECT 1 FROM user_accounts AS a WHERE a.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM enrollment_invitations AS i WHERE i.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM meters AS m WHERE m.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM complaints AS q WHERE q.general_consumer_id = consumers.consumer_id);
SET @voltledger_d5_deleted_rows = ROW_COUNT();

-- Verify the effect of DELETE before ending the transaction.
SELECT @voltledger_d5_deleted_rows AS deleted_rows,
       COUNT(*) AS remaining_demo_rows
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD';

ROLLBACK;
SET @voltledger_d5_consumer_id = NULL;
-- END CAPTURE BLOCK Q03

-- BEGIN CAPTURE BLOCK Q04
-- Q04 | Trace each issued bill to its consumer, meter, recorded inputs and tariff.
SELECT b.bill_ref, c.consumer_ref, c.display_name AS consumer_name,
       m.serial_number AS meter_serial, b.billing_month,
       opening.cumulative_kwh AS opening_kwh, closing.cumulative_kwh AS closing_kwh,
       closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh,
       t.version_ref AS tariff_version, b.posted_total_inr AS billed_inr, b.due_date
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
INNER JOIN tariff_versions AS t ON t.tariff_version_id = b.tariff_version_id
WHERE b.billing_month >= DATE '2026-10-01'
  AND b.billing_month < DATE '2026-12-01'
ORDER BY b.billing_month, c.consumer_ref, m.serial_number, b.bill_ref;
-- END CAPTURE BLOCK Q04

-- BEGIN CAPTURE BLOCK Q05
-- Q05 | Review outstanding billed amounts at noon on 6 December in Asia/Kolkata.
-- Aggregate postings in UTC at bill grain before preserving unpaid bills with a LEFT JOIN.
WITH payment_totals AS (
    SELECT bill_id, SUM(posted_inr) AS paid_inr
    FROM payments
    WHERE posted_at <= TIMESTAMP '2026-12-06 06:30:00'
    GROUP BY bill_id
)
SELECT b.bill_ref, c.display_name AS consumer_name, b.billing_month,
       b.posted_total_inr AS billed_inr, COALESCE(p.paid_inr, 0.00) AS paid_inr,
       b.posted_total_inr - COALESCE(p.paid_inr, 0.00) AS outstanding_inr,
       CASE WHEN COALESCE(p.paid_inr, 0.00) = 0.00 THEN 'UNPAID'
            ELSE 'PARTIALLY_PAID'
       END AS payment_status,
       b.due_date,
       CASE WHEN b.due_date < DATE '2026-12-06' THEN 'YES' ELSE 'NO' END AS overdue
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
LEFT JOIN payment_totals AS p ON p.bill_id = b.bill_id
WHERE b.billing_month >= DATE '2026-10-01'
  AND b.billing_month < DATE '2026-12-01'
  AND b.posted_total_inr > COALESCE(p.paid_inr, 0.00)
ORDER BY overdue DESC, b.due_date, outstanding_inr DESC, b.bill_ref;
-- END CAPTURE BLOCK Q05

-- BEGIN CAPTURE BLOCK Q06
-- Q06 | Find November meter-months above the same cohort's average usage.
WITH november_usage AS (
    SELECT b.bill_id, b.meter_id, b.billing_month,
           closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh
    FROM bills AS b
    INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
    INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
    WHERE b.billing_month = DATE '2026-11-01'
),
compared AS (
    SELECT meter_id, bill_id, billing_month, consumption_kwh,
           (SELECT AVG(CAST(consumption_kwh AS DECIMAL(32, 12)))
            FROM november_usage) AS cohort_average_kwh
    FROM november_usage
)
SELECT c.display_name AS consumer_name, m.serial_number AS meter_serial,
       u.billing_month, u.consumption_kwh,
       ROUND(u.cohort_average_kwh, 3) AS cohort_average_kwh
FROM compared AS u
INNER JOIN meters AS m ON m.meter_id = u.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
WHERE u.consumption_kwh > u.cohort_average_kwh
ORDER BY u.consumption_kwh DESC, m.serial_number, u.bill_id;
-- END CAPTURE BLOCK Q06

-- BEGIN CAPTURE BLOCK Q07
-- Q07 | Find consumers with at least one unresolved case at the fixed cutoff.
-- The three complaint anchors are mutually exclusive. The greatest sequence is current.
SELECT c.consumer_ref, c.display_name AS consumer_name
FROM consumers AS c
WHERE EXISTS (
    SELECT 1
    FROM complaints AS q
    LEFT JOIN meters AS context_meter ON context_meter.meter_id = q.context_meter_id
    LEFT JOIN bills AS context_bill ON context_bill.bill_id = q.context_bill_id
    LEFT JOIN meters AS bill_meter ON bill_meter.meter_id = context_bill.meter_id
    INNER JOIN complaint_events AS current_event
        ON current_event.complaint_id = q.complaint_id
       AND current_event.event_seq = (
           SELECT MAX(e.event_seq)
           FROM complaint_events AS e
           WHERE e.complaint_id = q.complaint_id
             AND e.event_at <= TIMESTAMP '2026-12-06 06:30:00'
       )
    WHERE COALESCE(q.general_consumer_id, context_meter.consumer_id, bill_meter.consumer_id) = c.consumer_id
      AND current_event.new_status IN ('OPEN', 'IN_PROGRESS')
)
ORDER BY c.consumer_ref;
-- END CAPTURE BLOCK Q07

-- BEGIN CAPTURE BLOCK Q08
-- Q08 | Find consumers whose combined metered November usage exceeds 300 kWh.
SELECT c.consumer_ref, c.display_name AS consumer_name,
       COUNT(DISTINCT b.meter_id) AS billed_meters,
       SUM(closing.cumulative_kwh - opening.cumulative_kwh) AS total_consumption_kwh,
       SUM(b.posted_total_inr) AS total_billed_inr
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
WHERE b.billing_month = DATE '2026-11-01'
GROUP BY c.consumer_id, c.consumer_ref, c.display_name
HAVING SUM(closing.cumulative_kwh - opening.cumulative_kwh) > 300.000
ORDER BY total_consumption_kwh DESC, c.consumer_ref;
-- END CAPTURE BLOCK Q08

-- BEGIN CAPTURE BLOCK O01_01
ANALYZE TABLE payments;

EXPLAIN FORMAT=TRADITIONAL
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00'
INTO @d7_before_payment_count, @d7_before_revenue_inr;
-- END CAPTURE BLOCK O01_01

-- BEGIN CAPTURE BLOCK O01_02
-- O01 experiment only. Execute after capturing the baseline in voltledger_test.
CREATE INDEX ix_payments_posted_at ON voltledger_test.payments (posted_at);
SHOW INDEX FROM payments WHERE Key_name = 'ix_payments_posted_at';
-- END CAPTURE BLOCK O01_02

-- BEGIN CAPTURE BLOCK O01_03
ANALYZE TABLE payments;

EXPLAIN FORMAT=TRADITIONAL
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';
-- END CAPTURE BLOCK O01_03

-- BEGIN CAPTURE BLOCK O01_04
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00'
INTO @d7_after_payment_count, @d7_after_revenue_inr;
SELECT @d7_before_payment_count AS before_payments, @d7_before_revenue_inr AS before_inr,
       @d7_after_payment_count AS after_payments, @d7_after_revenue_inr AS after_inr,
       CASE WHEN @d7_before_payment_count = @d7_after_payment_count
                  AND @d7_before_revenue_inr = @d7_after_revenue_inr
            THEN 'MATCH' ELSE 'CHECK' END AS result_comparison;
-- END CAPTURE BLOCK O01_04

-- BEGIN CAPTURE BLOCK O01_CLEANUP
-- Remove only the experimental index created by O01 after preserving its plans.
DROP INDEX ix_payments_posted_at ON voltledger_test.payments;
SELECT (SELECT COUNT(*) FROM consumers WHERE consumer_ref = 'CV-D5-CRUD') AS demo_rows,
       (SELECT COUNT(*) FROM payments) AS payment_rows,
       (SELECT COUNT(*) FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payments'
          AND INDEX_NAME = 'ix_payments_posted_at') AS experiment_index_entries;
-- END CAPTURE BLOCK O01_CLEANUP
