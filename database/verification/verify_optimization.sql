-- Read-only inventory and scope controls for O01.
SELECT DATABASE() AS target_schema, CURRENT_USER() AS authenticated_account,
       VERSION() AS server_version, @@session.time_zone AS session_time_zone,
       @@session.foreign_key_checks AS foreign_key_checks, @@session.sql_mode AS sql_mode;

SHOW INDEX FROM payments;

SELECT INDEX_NAME, NON_UNIQUE, SEQ_IN_INDEX, COLUMN_NAME, INDEX_TYPE, IS_VISIBLE
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME = 'payments'
ORDER BY INDEX_NAME, SEQ_IN_INDEX;

SELECT COUNT(*) AS payment_rows, SUM(posted_inr) AS posted_inr
FROM payments;
