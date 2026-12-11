-- O01 | Collections on 19 November 2026, Asia/Kolkata.
-- Run this same aggregate before and after the temporary index.
SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
