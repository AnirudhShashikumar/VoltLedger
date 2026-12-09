-- Q01 INSERT. Run Q01, Q02 and Q03 in order in a fresh V2 owner session with stop-on-error.
START TRANSACTION;
SET @r5_demo_id := NULL, @r5_updated_rows := NULL;

SELECT COUNT(*) AS existing_demo_consumers
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

INSERT INTO consumer (consumer_ref, full_name, contact_phone, contact_email, postal_address)
VALUES ('VL-R5-CRUD-001', 'R5 Workshop Desk', 'DEMO-R5-0100',
        'demo-r5@voltledger.example.invalid', 'Assessed SQL Demo Ward, Bengaluru');
SET @r5_inserted_rows := ROW_COUNT();
SET @r5_demo_id := IF(@r5_inserted_rows = 1, LAST_INSERT_ID(), NULL);

SELECT @r5_inserted_rows AS inserted_rows, c.consumer_id, c.consumer_ref,
       c.full_name AS consumer_name, c.contact_phone, c.status
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

-- Q02 UPDATE. Continue in the same owner session and transaction opened by Q01.
SELECT c.consumer_ref, c.contact_phone AS original_contact_phone
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

UPDATE consumer
SET contact_phone = 'DEMO-R5-0101'
WHERE consumer_ref = 'VL-R5-CRUD-001' AND consumer_id = @r5_demo_id;
SET @r5_updated_rows := ROW_COUNT();

SELECT @r5_updated_rows AS updated_rows, c.consumer_id, c.consumer_ref,
       c.contact_phone AS updated_contact_phone
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

-- Q03 DELETE. Finish the Q01-Q03 owner transaction in the same session.
SELECT c.consumer_ref,
       (SELECT COUNT(*) FROM meter AS m WHERE m.consumer_id = c.consumer_id) AS dependent_meters,
       (SELECT COUNT(*) FROM complaint AS q
        WHERE q.general_consumer_id = c.consumer_id) AS direct_complaints,
       (SELECT COUNT(*) FROM complaint AS q
        INNER JOIN bill AS b ON b.bill_id = q.bill_id
        INNER JOIN meter AS m ON m.meter_id = b.meter_id
        WHERE m.consumer_id = c.consumer_id) AS bill_linked_complaints
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

DELETE FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001' AND consumer_id = @r5_demo_id
  AND @r5_updated_rows = 1
  AND NOT EXISTS (SELECT 1 FROM meter AS m WHERE m.consumer_id = consumer.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM complaint AS q WHERE q.general_consumer_id = consumer.consumer_id);
SET @r5_deleted_rows := ROW_COUNT();

SELECT @r5_deleted_rows AS deleted_rows, COUNT(*) AS remaining_after_delete
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

ROLLBACK;
SET @r5_demo_id := NULL, @r5_updated_rows := NULL;

SELECT COUNT(*) AS remaining_after_rollback
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

-- Q04 INNER JOIN. Return one detail row for every canonical bill.
SELECT b.bill_id, c.consumer_ref, c.full_name AS consumer_name, m.meter_number,
       b.opening_month AS billing_month, r_open.cumulative_kwh AS opening_kwh,
       r_close.cumulative_kwh AS closing_kwh,
       r_close.cumulative_kwh - r_open.cumulative_kwh AS consumption_kwh,
       b.posted_amount_inr AS billed_inr, b.due_on AS due_date
FROM bill AS b
INNER JOIN meter AS m ON m.meter_id = b.meter_id
INNER JOIN consumer AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_reading AS r_open
    ON r_open.meter_id = b.meter_id AND r_open.reading_month = b.opening_month
INNER JOIN meter_reading AS r_close
    ON r_close.meter_id = b.meter_id AND r_close.reading_month = b.closing_month
WHERE b.opening_month >= DATE '2026-09-01' AND b.opening_month < DATE '2026-12-01'
ORDER BY b.opening_month, c.consumer_ref, m.meter_number, b.bill_id;

-- Q05 LEFT JOIN. Reference date: 9 December 2026 end of day in Asia/Kolkata.
WITH payment_totals AS (
    SELECT p.bill_id, SUM(p.amount_inr) AS paid_inr
    FROM payment AS p
    WHERE p.posted_at < TIMESTAMP '2026-12-09 18:30:00'
    GROUP BY p.bill_id
), balances AS (
    SELECT b.bill_id, b.meter_id, b.opening_month, b.due_on,
           b.posted_amount_inr AS billed_inr,
           COALESCE(p.paid_inr, 0.00) AS paid_inr,
           b.posted_amount_inr - COALESCE(p.paid_inr, 0.00) AS outstanding_inr
    FROM bill AS b
    LEFT JOIN payment_totals AS p ON p.bill_id = b.bill_id
    WHERE b.issued_on <= DATE '2026-12-09'
)
SELECT d.bill_id, c.consumer_ref, c.full_name AS consumer_name, m.meter_number,
       d.opening_month AS billing_month, d.due_on AS due_date,
       d.billed_inr, d.paid_inr, d.outstanding_inr,
       CASE WHEN d.paid_inr = 0 THEN 'UNPAID' ELSE 'PARTIALLY_PAID' END AS payment_status,
       CASE WHEN d.due_on < DATE '2026-12-09' THEN 'YES' ELSE 'NO' END AS overdue
FROM balances AS d
INNER JOIN meter AS m ON m.meter_id = d.meter_id
INNER JOIN consumer AS c ON c.consumer_id = m.consumer_id
WHERE d.outstanding_inr > 0
ORDER BY d.due_on, d.bill_id;

-- Q06 Scalar AVG subquery. The November population includes zero-use bills.
WITH november_usage AS (
    SELECT b.bill_id, b.meter_id, b.opening_month,
           r_close.cumulative_kwh - r_open.cumulative_kwh AS consumption_kwh
    FROM bill AS b
    INNER JOIN meter_reading AS r_open
        ON r_open.meter_id = b.meter_id AND r_open.reading_month = b.opening_month
    INNER JOIN meter_reading AS r_close
        ON r_close.meter_id = b.meter_id AND r_close.reading_month = b.closing_month
    WHERE b.opening_month = DATE '2026-11-01'
), cohort AS (
    SELECT (SELECT AVG(n.consumption_kwh) FROM november_usage AS n) AS average_kwh
)
SELECT u.bill_id, c.consumer_ref, c.full_name AS consumer_name, m.meter_number,
       u.opening_month AS billing_month, u.consumption_kwh,
       a.average_kwh AS november_average_kwh
FROM november_usage AS u
INNER JOIN meter AS m ON m.meter_id = u.meter_id
INNER JOIN consumer AS c ON c.consumer_id = m.consumer_id
CROSS JOIN cohort AS a
WHERE u.consumption_kwh > a.average_kwh
ORDER BY u.consumption_kwh DESC, u.bill_id;

-- Q07 Correlated EXISTS. Return a consumer once if either complaint path qualifies.
SELECT c.consumer_ref, c.full_name AS consumer_name
FROM consumer AS c
WHERE EXISTS (
    SELECT 1
    FROM complaint AS q
    LEFT JOIN bill AS b ON b.bill_id = q.bill_id
    LEFT JOIN meter AS m ON m.meter_id = b.meter_id
    WHERE q.status IN ('OPEN', 'IN_PROGRESS')
      AND (q.general_consumer_id = c.consumer_id OR m.consumer_id = c.consumer_id)
)
ORDER BY c.consumer_ref;

-- Q08 GROUP BY and HAVING. Combine November usage across each consumer's meters.
SELECT c.consumer_ref, c.full_name AS consumer_name,
       COUNT(DISTINCT m.meter_id) AS billed_meters,
       SUM(r_close.cumulative_kwh - r_open.cumulative_kwh) AS total_consumption_kwh
FROM consumer AS c
INNER JOIN meter AS m ON m.consumer_id = c.consumer_id
INNER JOIN bill AS b ON b.meter_id = m.meter_id
INNER JOIN meter_reading AS r_open
    ON r_open.meter_id = b.meter_id AND r_open.reading_month = b.opening_month
INNER JOIN meter_reading AS r_close
    ON r_close.meter_id = b.meter_id AND r_close.reading_month = b.closing_month
WHERE b.opening_month = DATE '2026-11-01'
GROUP BY c.consumer_id, c.consumer_ref, c.full_name
HAVING SUM(r_close.cumulative_kwh - r_open.cumulative_kwh) > 500.000
ORDER BY total_consumption_kwh DESC, c.consumer_ref;
