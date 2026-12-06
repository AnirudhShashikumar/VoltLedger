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
