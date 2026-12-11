-- R7 | Check complete Workbench results against the independent R5 ordered grids.
SET SESSION group_concat_max_len = 65536;

SELECT 'Q04' AS query_id, COUNT(*) AS result_rows, SUM(consumption_kwh) AS total_usage_kwh, SUM(billed_inr) AS billed_inr,
       SHA2(GROUP_CONCAT(SHA2(CONCAT_WS(CHAR(9), bill_id, consumer_ref, consumer_name, meter_number, billing_month, opening_kwh, closing_kwh, consumption_kwh, billed_inr, due_date), 256)
             ORDER BY billing_month, consumer_ref, meter_number, bill_id SEPARATOR ''), 256) AS ordered_grid_sha256
FROM (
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
ORDER BY b.opening_month, c.consumer_ref, m.meter_number, b.bill_id
) AS assessed;

SELECT 'Q05' AS query_id, COUNT(*) AS result_rows, SUM(billed_inr) AS billed_inr, SUM(paid_inr) AS paid_inr, SUM(outstanding_inr) AS total_outstanding_inr,
       SUM(payment_status = 'UNPAID') AS unpaid, SUM(payment_status = 'PARTIALLY_PAID') AS partial, SUM(overdue = 'YES') AS overdue,
       SHA2(GROUP_CONCAT(SHA2(CONCAT_WS(CHAR(9), bill_id, consumer_ref, consumer_name, meter_number, billing_month, due_date, billed_inr, paid_inr, outstanding_inr, payment_status, overdue), 256)
             ORDER BY due_date, bill_id SEPARATOR ''), 256) AS ordered_grid_sha256
FROM (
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
ORDER BY d.due_on, d.bill_id
) AS assessed;

SELECT 'Q06' AS query_id, COUNT(*) AS result_rows,
       SHA2(GROUP_CONCAT(SHA2(CONCAT_WS(CHAR(9), bill_id, consumer_ref, consumer_name, meter_number, billing_month, consumption_kwh, november_average_kwh), 256)
             ORDER BY consumption_kwh DESC, bill_id SEPARATOR ''), 256) AS ordered_grid_sha256
FROM (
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
ORDER BY u.consumption_kwh DESC, u.bill_id
) AS assessed;

SELECT 'Q07' AS query_id, COUNT(*) AS result_rows,
       SHA2(GROUP_CONCAT(SHA2(CONCAT_WS(CHAR(9), consumer_ref, consumer_name), 256)
             ORDER BY consumer_ref SEPARATOR ''), 256) AS ordered_grid_sha256
FROM (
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
ORDER BY c.consumer_ref
) AS assessed;

SELECT 'Q08' AS query_id, COUNT(*) AS result_rows,
       SHA2(GROUP_CONCAT(SHA2(CONCAT_WS(CHAR(9), consumer_ref, consumer_name, billed_meters, total_consumption_kwh), 256)
             ORDER BY total_consumption_kwh DESC, consumer_ref SEPARATOR ''), 256) AS ordered_grid_sha256
FROM (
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
ORDER BY total_consumption_kwh DESC, c.consumer_ref
) AS assessed;

SET SESSION group_concat_max_len = DEFAULT;
