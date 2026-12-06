-- O01 | Reconcile successful electricity payment collections on 20 November 2026 IST.
-- UTC bounds correspond to local midnight on 20 November through local midnight on 21 November.
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';
