-- Read-only D5 controls. Run before and after Q01-Q08 in the selected D4 schema.
-- This session setting refreshes the auto-increment observation in INFORMATION_SCHEMA.
SET SESSION information_schema_stats_expiry = 0;

SELECT 'session', DATABASE(), CURRENT_USER(), VERSION(), @@session.foreign_key_checks,
       FIND_IN_SET('ONLY_FULL_GROUP_BY', @@session.sql_mode) > 0,
       (FIND_IN_SET('STRICT_TRANS_TABLES', @@session.sql_mode) > 0
        OR FIND_IN_SET('STRICT_ALL_TABLES', @@session.sql_mode) > 0);

SELECT 'consumer_count_and_demo_ref', COUNT(*),
       SUM(consumer_ref = 'CV-D5-CRUD')
FROM consumers;

SELECT 'consumer_auto_increment', AUTO_INCREMENT
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'consumers';

-- Compare independent ledger totals across all issued bills and posted payments.
SELECT 'ledger_inr', billed.total, paid.total, billed.total - paid.total
FROM (SELECT SUM(posted_total_inr) AS total FROM bills) AS billed
CROSS JOIN (
    SELECT SUM(posted_inr) AS total FROM payments
    WHERE posted_at <= TIMESTAMP '2026-12-06 06:30:00'
) AS paid;
