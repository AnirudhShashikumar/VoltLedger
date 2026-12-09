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
