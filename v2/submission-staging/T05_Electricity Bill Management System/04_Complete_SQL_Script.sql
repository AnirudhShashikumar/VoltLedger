-- 01  Electricity Bill Management System | VoltLedger V2 | Team T05
-- DBMS (1BCS303), BMS Institute of Technology and Management, 2026-27.
-- MySQL 8.4.13. Use a new connection with a non-root account and an empty
-- default schema reserved for this evaluation. Have an administrator create
-- it first, e.g. CREATE DATABASE academic_billing CHARACTER SET utf8mb4
-- COLLATE utf8mb4_0900_ai_ci, and scope SELECT, INSERT, UPDATE, DELETE,
-- CREATE, REFERENCES, INDEX, CREATE ROUTINE and EXECUTE to that schema.
-- Workbench: select the default schema, enable Run > Stop on Error, and
-- execute the entire script in one connection.
-- CLI: mysql -u your_user -p --database=academic_billing --default-character-set=utf8mb4 --batch --raw --skip-force --skip-reconnect < 04_Complete_SQL_Script.sql
-- Keep stop-on-error enabled for the safety checks and DELIMITER handling.
-- DDL commits implicitly. This script is a fresh installation, and the seed
-- commits separately. If a run fails, close the connection, inspect the
-- target, and use a separately authorized empty schema for a clean retry.
-- The synthetic fixture uses the 9 Dec 2026 end-of-day Asia/Kolkata cutoff
-- for reporting. Stored timestamps and session comparisons use UTC.

-- 02  Session configuration
SET NAMES utf8mb4 COLLATE utf8mb4_0900_ai_ci;
SET SESSION information_schema_stats_expiry = 0;
SET SESSION div_precision_increment = 4;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION time_zone = '+00:00';

-- 03  Target-schema and emptiness checks
SET @r9_target_error = CASE
    WHEN DATABASE() IS NULL THEN 'No default schema selected'
    WHEN NOT REGEXP_LIKE(VERSION(), '^8[.]4[.]') THEN 'MySQL 8.4 is required'
    WHEN SUBSTRING_INDEX(CURRENT_USER(), '@', 1) = 'root' THEN 'Use the scoped non-root account'
    WHEN @@SESSION.autocommit <> 1 THEN 'Use a fresh autocommit session'
    WHEN @@SESSION.foreign_key_checks <> 1 OR @@SESSION.unique_checks <> 1
        THEN 'Foreign-key and unique checks must be enabled'
    WHEN EXISTS (SELECT 1 FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE())
      OR EXISTS (SELECT 1 FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE())
      OR EXISTS (SELECT 1 FROM information_schema.EVENTS WHERE EVENT_SCHEMA = DATABASE())
      OR EXISTS (SELECT 1 FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA = DATABASE())
        THEN 'Selected schema is not empty'
    WHEN NOT EXISTS (
        SELECT 1 FROM information_schema.SCHEMATA WHERE SCHEMA_NAME = DATABASE()
        AND DEFAULT_CHARACTER_SET_NAME = 'utf8mb4' AND DEFAULT_COLLATION_NAME = 'utf8mb4_0900_ai_ci'
    ) THEN 'Use utf8mb4 with utf8mb4_0900_ai_ci for the default schema'
    ELSE NULL
END;

SELECT COALESCE(@r9_target_error, 'R9_TARGET_OK') AS r9_target_status;
SELECT IF(
    @r9_target_error IS NULL, 'PASS',
    JSON_EXTRACT(@r9_target_error, '$')
) AS r9_preflight;

SELECT DATABASE() AS selected_schema, CURRENT_USER() AS authenticated_account,
       VERSION() AS mysql_version, @@SESSION.time_zone AS session_time_zone,
       @@SESSION.sql_mode AS session_sql_mode;

-- 04  Seven InnoDB tables
-- The definitions below include all seven primary keys, six alternate keys,
-- eight foreign keys, 23 enforced CHECKs and the original indexes.
CREATE TABLE consumer (
    consumer_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    consumer_ref VARCHAR(24) COLLATE utf8mb4_0900_bin NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    contact_phone VARCHAR(24) NOT NULL,
    contact_email VARCHAR(254) NULL DEFAULT NULL,
    postal_address VARCHAR(255) NOT NULL,
    status VARCHAR(8) COLLATE utf8mb4_0900_bin NOT NULL DEFAULT 'ACTIVE',
    PRIMARY KEY (consumer_id),
    UNIQUE KEY ak_consumer_ref (consumer_ref),
    CONSTRAINT ck_consumer_ref CHECK (CHAR_LENGTH(TRIM(consumer_ref)) > 0),
    CONSTRAINT ck_consumer_name CHECK (CHAR_LENGTH(TRIM(full_name)) > 0),
    CONSTRAINT ck_consumer_phone CHECK (CHAR_LENGTH(TRIM(contact_phone)) > 0),
    CONSTRAINT ck_consumer_email CHECK (contact_email IS NULL OR CHAR_LENGTH(TRIM(contact_email)) > 0),
    CONSTRAINT ck_consumer_address CHECK (CHAR_LENGTH(TRIM(postal_address)) > 0),
    CONSTRAINT ck_consumer_status CHECK (status IN ('ACTIVE', 'INACTIVE'))
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE TABLE meter (
    meter_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    consumer_id INT UNSIGNED NOT NULL,
    meter_number VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    installed_on DATE NOT NULL,
    status VARCHAR(7) COLLATE utf8mb4_0900_bin NOT NULL DEFAULT 'ACTIVE',
    PRIMARY KEY (meter_id),
    UNIQUE KEY ak_meter_number (meter_number),
    KEY ix_meter_consumer (consumer_id),
    CONSTRAINT fk_meter_consumer FOREIGN KEY (consumer_id) REFERENCES consumer (consumer_id),
    CONSTRAINT ck_meter_number CHECK (CHAR_LENGTH(TRIM(meter_number)) > 0),
    CONSTRAINT ck_meter_status CHECK (status IN ('ACTIVE', 'RETIRED'))
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE TABLE meter_reading (
    meter_id INT UNSIGNED NOT NULL,
    reading_month DATE NOT NULL,
    cumulative_kwh DECIMAL(12,3) NOT NULL,
    recorded_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (meter_id, reading_month),
    CONSTRAINT fk_reading_meter FOREIGN KEY (meter_id) REFERENCES meter (meter_id),
    CONSTRAINT ck_reading_month CHECK (DAYOFMONTH(reading_month) = 1),
    CONSTRAINT ck_reading_kwh CHECK (cumulative_kwh >= 0)
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE TABLE tariff (
    tariff_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    effective_month DATE NOT NULL,
    lower_kwh DECIMAL(12,3) NOT NULL,
    rate_inr_per_kwh DECIMAL(8,4) NOT NULL,
    PRIMARY KEY (tariff_id),
    UNIQUE KEY ak_tariff_breakpoint (effective_month, lower_kwh),
    CONSTRAINT ck_tariff_month CHECK (DAYOFMONTH(effective_month) = 1),
    CONSTRAINT ck_tariff_lower CHECK (lower_kwh >= 0),
    CONSTRAINT ck_tariff_rate CHECK (rate_inr_per_kwh > 0)
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE TABLE bill (
    bill_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    meter_id INT UNSIGNED NOT NULL,
    opening_month DATE NOT NULL,
    closing_month DATE GENERATED ALWAYS AS (DATE_ADD(opening_month, INTERVAL 1 MONTH)) STORED NOT NULL,
    issued_on DATE NOT NULL,
    due_on DATE NOT NULL,
    posted_amount_inr DECIMAL(16,2) NOT NULL,
    PRIMARY KEY (bill_id),
    UNIQUE KEY ak_bill_opening (meter_id, opening_month),
    UNIQUE KEY ak_bill_closing (meter_id, closing_month),
    CONSTRAINT fk_bill_meter FOREIGN KEY (meter_id) REFERENCES meter (meter_id),
    CONSTRAINT fk_bill_opening FOREIGN KEY (meter_id, opening_month)
        REFERENCES meter_reading (meter_id, reading_month),
    CONSTRAINT fk_bill_closing FOREIGN KEY (meter_id, closing_month)
        REFERENCES meter_reading (meter_id, reading_month),
    CONSTRAINT ck_bill_due CHECK (due_on > issued_on),
    CONSTRAINT ck_bill_amount CHECK (posted_amount_inr >= 0)
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE TABLE payment (
    payment_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_id INT UNSIGNED NOT NULL,
    receipt_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    amount_inr DECIMAL(16,2) NOT NULL,
    posted_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    method VARCHAR(13) COLLATE utf8mb4_0900_bin NOT NULL,
    PRIMARY KEY (payment_id),
    UNIQUE KEY ak_payment_receipt (receipt_ref),
    KEY ix_payment_bill (bill_id),
    CONSTRAINT fk_payment_bill FOREIGN KEY (bill_id) REFERENCES bill (bill_id),
    CONSTRAINT ck_payment_receipt CHECK (CHAR_LENGTH(TRIM(receipt_ref)) > 0),
    CONSTRAINT ck_payment_amount CHECK (amount_inr > 0),
    CONSTRAINT ck_payment_method CHECK (method IN ('CASH', 'UPI', 'BANK_TRANSFER'))
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE TABLE complaint (
    complaint_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    general_consumer_id INT UNSIGNED NULL DEFAULT NULL,
    bill_id INT UNSIGNED NULL DEFAULT NULL,
    subject VARCHAR(120) NOT NULL,
    description VARCHAR(1000) NOT NULL,
    opened_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    status VARCHAR(11) COLLATE utf8mb4_0900_bin NOT NULL DEFAULT 'OPEN',
    resolved_at DATETIME(6) NULL DEFAULT NULL,
    resolution_note VARCHAR(500) NULL DEFAULT NULL,
    PRIMARY KEY (complaint_id),
    KEY ix_complaint_consumer (general_consumer_id),
    KEY ix_complaint_bill (bill_id),
    CONSTRAINT fk_complaint_consumer FOREIGN KEY (general_consumer_id) REFERENCES consumer (consumer_id),
    CONSTRAINT fk_complaint_bill FOREIGN KEY (bill_id) REFERENCES bill (bill_id),
    CONSTRAINT ck_complaint_context CHECK ((general_consumer_id IS NOT NULL) <> (bill_id IS NOT NULL)),
    CONSTRAINT ck_complaint_subject CHECK (CHAR_LENGTH(TRIM(subject)) > 0),
    CONSTRAINT ck_complaint_description CHECK (CHAR_LENGTH(TRIM(description)) > 0),
    CONSTRAINT ck_complaint_status CHECK (status IN ('OPEN', 'IN_PROGRESS', 'RESOLVED')),
    CONSTRAINT ck_complaint_resolution CHECK (
        (status IN ('OPEN', 'IN_PROGRESS') AND resolved_at IS NULL AND resolution_note IS NULL)
        OR (status = 'RESOLVED' AND resolved_at IS NOT NULL AND resolved_at >= opened_at
            AND resolution_note IS NOT NULL AND CHAR_LENGTH(TRIM(resolution_note)) > 0)
    )
) ENGINE = InnoDB DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- 05  Constraint and catalog inventory
SELECT CONSTRAINT_TYPE, COUNT(*) AS defined_constraints
FROM information_schema.TABLE_CONSTRAINTS
WHERE TABLE_SCHEMA = DATABASE()
GROUP BY CONSTRAINT_TYPE ORDER BY CONSTRAINT_TYPE;

-- 06  Approved guarded operations
SELECT IF(
    DATABASE() IS NOT NULL
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()
         AND TABLE_TYPE = 'BASE TABLE'
         AND TABLE_NAME IN ('consumer', 'meter', 'meter_reading', 'tariff', 'bill', 'payment', 'complaint')) = 7
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()) = 7
    AND NOT EXISTS (SELECT 1 FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE())
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1,
    'V2 routine target verified',
    JSON_EXTRACT('R3 requires the seven V2 tables and an empty routine catalog', '$')
) AS preflight;

DELIMITER $$

CREATE PROCEDURE assert_tariff_schedule(IN p_effective_month DATE)
    READS SQL DATA SQL SECURITY INVOKER
BEGIN
    DECLARE v_slabs INT;
    DECLARE v_first DECIMAL(12,3);
    DECLARE v_min_rate DECIMAL(8,4);
    DECLARE v_max_rate DECIMAL(8,4);
    DECLARE v_rate_drops INT;

    SELECT COUNT(*), MIN(lower_kwh), MIN(rate_inr_per_kwh), MAX(rate_inr_per_kwh),
           SUM(rate_inr_per_kwh < previous_rate)
      INTO v_slabs, v_first, v_min_rate, v_max_rate, v_rate_drops
    FROM (
        SELECT lower_kwh, rate_inr_per_kwh,
               LAG(rate_inr_per_kwh) OVER (ORDER BY lower_kwh) AS previous_rate
        FROM tariff WHERE effective_month = p_effective_month
    ) AS ordered;

    IF v_slabs < 2 OR v_first <> 0 OR v_min_rate <= 0
       OR v_min_rate = v_max_rate OR v_rate_drops > 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid progressive tariff schedule';
    END IF;
END$$

CREATE PROCEDURE publish_tariff(IN p_effective_month DATE, IN p_breakpoints JSON)
    MODIFIES SQL DATA SQL SECURITY DEFINER
BEGIN
    DECLARE v_lock_name VARCHAR(64);
    DECLARE v_locked INT DEFAULT 0;
    DECLARE v_started BOOLEAN DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF v_started THEN ROLLBACK; END IF;
        IF v_locked = 1 THEN DO RELEASE_LOCK(v_lock_name); END IF;
        RESIGNAL;
    END;

    IF @@autocommit <> 1 OR @@foreign_key_checks <> 1 OR @@unique_checks <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Use a clean autocommit session with integrity checks enabled';
    END IF;
    IF p_effective_month IS NULL OR DAYOFMONTH(p_effective_month) <> 1
       OR p_breakpoints IS NULL OR JSON_TYPE(p_breakpoints) <> 'ARRAY'
       OR JSON_LENGTH(p_breakpoints) < 2 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Supply a first-of-month date and at least two tariff breakpoints';
    END IF;
    IF EXISTS (
        SELECT 1
        FROM JSON_TABLE(p_breakpoints, '$[*]' COLUMNS (
            lower_value VARCHAR(80) PATH '$.lower_kwh',
            rate_value VARCHAR(80) PATH '$.rate_inr_per_kwh'
        )) AS input
        WHERE lower_value IS NULL OR rate_value IS NULL
           OR NOT REGEXP_LIKE(lower_value, '^[0-9]{1,9}([.][0-9]{1,3})?$')
           OR NOT REGEXP_LIKE(rate_value, '^[0-9]{1,4}([.][0-9]{1,4})?$')
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tariff breakpoints or rates have invalid precision';
    END IF;

    SET v_lock_name = CONCAT('voltledger.tariff.', LEFT(SHA2(DATABASE(), 256), 46));
    SET v_locked = GET_LOCK(v_lock_name, 8);
    IF NOT (v_locked <=> 1) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tariff publication is busy';
    END IF;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    SET v_started = TRUE;

    IF p_effective_month <= (SELECT MAX(effective_month) FROM tariff)
       OR p_effective_month <= (SELECT MAX(opening_month) FROM bill) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tariff month must follow all published tariffs and posted bill months';
    END IF;

    INSERT INTO tariff (effective_month, lower_kwh, rate_inr_per_kwh)
    SELECT p_effective_month, CAST(lower_value AS DECIMAL(12,3)), CAST(rate_value AS DECIMAL(8,4))
    FROM JSON_TABLE(p_breakpoints, '$[*]' COLUMNS (
        lower_value VARCHAR(80) PATH '$.lower_kwh',
        rate_value VARCHAR(80) PATH '$.rate_inr_per_kwh'
    )) AS input
    ORDER BY CAST(lower_value AS DECIMAL(12,3));

    CALL assert_tariff_schedule(p_effective_month);
    COMMIT;
    SET v_started = FALSE;
    DO RELEASE_LOCK(v_lock_name);
    SET v_locked = 0;
END$$

CREATE PROCEDURE record_reading(
    IN p_meter_id INT UNSIGNED, IN p_month DATE, IN p_kwh VARCHAR(32), IN p_correct BOOLEAN
)
    MODIFIES SQL DATA SQL SECURITY DEFINER
BEGIN
    DECLARE v_installed_on DATE;
    DECLARE v_status VARCHAR(7);
    DECLARE v_kwh DECIMAL(12,3);
    DECLARE v_previous DECIMAL(12,3);
    DECLARE v_next DECIMAL(12,3);
    DECLARE v_exists BOOLEAN;
    DECLARE v_started BOOLEAN DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF v_started THEN ROLLBACK; END IF;
        RESIGNAL;
    END;

    IF @@autocommit <> 1 OR @@foreign_key_checks <> 1 OR @@unique_checks <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Use a clean autocommit session with integrity checks enabled';
    END IF;
    IF p_month IS NULL OR DAYOFMONTH(p_month) <> 1
       OR p_month > DATE(UTC_TIMESTAMP() + INTERVAL 330 MINUTE)
       OR p_correct IS NULL OR p_correct NOT IN (0, 1)
       OR p_kwh IS NULL OR NOT REGEXP_LIKE(p_kwh, '^[0-9]{1,9}([.][0-9]{1,3})?$') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid observation month, register value or correction flag';
    END IF;

    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    SET v_started = TRUE;
    SELECT installed_on, status INTO v_installed_on, v_status
    FROM meter WHERE meter_id = p_meter_id FOR UPDATE;
    IF v_installed_on IS NULL OR v_status <> 'ACTIVE' OR p_month < v_installed_on THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Observation is outside an active meter period';
    END IF;

    SET v_exists = EXISTS (SELECT 1 FROM meter_reading WHERE meter_id = p_meter_id AND reading_month = p_month);
    IF v_exists <> p_correct THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Observation already exists or has nothing to correct';
    END IF;
    IF p_correct AND (
        EXISTS (SELECT 1 FROM bill WHERE meter_id = p_meter_id AND opening_month = p_month)
        OR EXISTS (SELECT 1 FROM bill WHERE meter_id = p_meter_id AND closing_month = p_month)
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A posted bill pins this observation';
    END IF;

    SET v_kwh = CAST(p_kwh AS DECIMAL(12,3));
    SET v_previous = (SELECT cumulative_kwh FROM meter_reading
                      WHERE meter_id = p_meter_id AND reading_month < p_month
                      ORDER BY reading_month DESC LIMIT 1);
    SET v_next = (SELECT cumulative_kwh FROM meter_reading
                  WHERE meter_id = p_meter_id AND reading_month > p_month
                  ORDER BY reading_month LIMIT 1);
    IF v_kwh < v_previous OR v_kwh > v_next THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Observation would make the register decrease';
    END IF;

    IF p_correct THEN
        UPDATE meter_reading SET cumulative_kwh = v_kwh
        WHERE meter_id = p_meter_id AND reading_month = p_month;
    ELSE
        INSERT INTO meter_reading (meter_id, reading_month, cumulative_kwh, recorded_at)
        VALUES (p_meter_id, p_month, v_kwh, UTC_TIMESTAMP(6));
    END IF;
    COMMIT;
    SET v_started = FALSE;
END$$

CREATE PROCEDURE issue_bill(
    IN p_meter_id INT UNSIGNED, IN p_month DATE, IN p_issued_on DATE, IN p_due_on DATE
)
    MODIFIES SQL DATA SQL SECURITY DEFINER
BEGIN
    DECLARE v_installed_on DATE;
    DECLARE v_close_month DATE;
    DECLARE v_due_on DATE;
    DECLARE v_opening DECIMAL(12,3);
    DECLARE v_closing DECIMAL(12,3);
    DECLARE v_usage DECIMAL(12,3);
    DECLARE v_allocated DECIMAL(22,3);
    DECLARE v_total DECIMAL(30,2);
    DECLARE v_effective_month DATE;
    DECLARE v_bill_id INT UNSIGNED;
    DECLARE v_lock_name VARCHAR(64);
    DECLARE v_locked INT DEFAULT 0;
    DECLARE v_started BOOLEAN DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF v_started THEN ROLLBACK; END IF;
        IF v_locked = 1 THEN DO RELEASE_LOCK(v_lock_name); END IF;
        RESIGNAL;
    END;

    IF @@autocommit <> 1 OR @@foreign_key_checks <> 1 OR @@unique_checks <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Use a clean autocommit session with integrity checks enabled';
    END IF;
    IF p_month IS NULL OR DAYOFMONTH(p_month) <> 1 OR p_issued_on IS NULL
       OR p_issued_on > DATE(UTC_TIMESTAMP() + INTERVAL 330 MINUTE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid billing month or issue date';
    END IF;
    SET v_close_month = DATE_ADD(p_month, INTERVAL 1 MONTH);
    SET v_due_on = COALESCE(p_due_on, DATE_ADD(p_issued_on, INTERVAL 15 DAY));
    IF p_issued_on < v_close_month OR v_due_on <= p_issued_on THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Bill must follow period closure and precede its due date';
    END IF;

    SET v_lock_name = CONCAT('voltledger.tariff.', LEFT(SHA2(DATABASE(), 256), 46));
    SET v_locked = GET_LOCK(v_lock_name, 8);
    IF NOT (v_locked <=> 1) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tariff selection is busy';
    END IF;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    SET v_started = TRUE;

    SELECT installed_on INTO v_installed_on FROM meter WHERE meter_id = p_meter_id FOR UPDATE;
    IF v_installed_on IS NULL OR p_month < v_installed_on THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Meter does not exist or predates eligibility for the period';
    END IF;
    IF EXISTS (SELECT 1 FROM bill WHERE meter_id = p_meter_id AND opening_month = p_month) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Bill already exists for this meter and month';
    END IF;

    SET v_opening = (SELECT cumulative_kwh FROM meter_reading
                     WHERE meter_id = p_meter_id AND reading_month = p_month);
    SET v_closing = (SELECT cumulative_kwh FROM meter_reading
                     WHERE meter_id = p_meter_id AND reading_month = v_close_month);
    IF v_opening IS NULL OR v_closing IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Both boundary observations are required';
    END IF;
    IF v_closing < v_opening THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Closing observation is below the opening reading';
    END IF;
    SET v_usage = v_closing - v_opening;
    SET v_effective_month = (SELECT MAX(effective_month) FROM tariff WHERE effective_month <= p_month);
    IF v_effective_month IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'No tariff applies to this billing month';
    END IF;
    CALL assert_tariff_schedule(v_effective_month);

    WITH bands AS (
        SELECT lower_kwh, rate_inr_per_kwh,
               LEAD(lower_kwh) OVER (ORDER BY lower_kwh) AS upper_kwh
        FROM tariff WHERE effective_month = v_effective_month
    ), allocations AS (
        SELECT GREATEST(0.000, LEAST(v_usage, COALESCE(upper_kwh, v_usage)) - lower_kwh) AS quantity,
               rate_inr_per_kwh
        FROM bands
    )
    SELECT SUM(quantity), SUM(ROUND(quantity * rate_inr_per_kwh, 2))
      INTO v_allocated, v_total
    FROM allocations;

    IF v_allocated <> v_usage OR v_total > 99999999999999.99 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Tariff allocation or posted amount is out of range';
    END IF;
    INSERT INTO bill (meter_id, opening_month, issued_on, due_on, posted_amount_inr)
    VALUES (p_meter_id, p_month, p_issued_on, v_due_on, v_total);
    SET v_bill_id = LAST_INSERT_ID();
    COMMIT;
    SET v_started = FALSE;
    DO RELEASE_LOCK(v_lock_name);
    SET v_locked = 0;
    SELECT v_bill_id AS bill_id, v_effective_month AS effective_month,
           v_usage AS usage_kwh, CAST(v_total AS DECIMAL(16,2)) AS posted_amount_inr;
END$$

CREATE PROCEDURE post_payment(
    IN p_bill_id INT UNSIGNED, IN p_receipt_ref VARCHAR(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin,
    IN p_amount VARCHAR(32), IN p_method VARCHAR(13) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin,
    IN p_posted_at DATETIME(6)
)
    MODIFIES SQL DATA SQL SECURITY DEFINER
BEGIN
    DECLARE v_bill_total DECIMAL(16,2);
    DECLARE v_issued_on DATE;
    DECLARE v_amount DECIMAL(16,2);
    DECLARE v_paid DECIMAL(24,2);
    DECLARE v_posted_at DATETIME(6);
    DECLARE v_payment_id INT UNSIGNED;
    DECLARE v_replayed BOOLEAN DEFAULT FALSE;
    DECLARE v_started BOOLEAN DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF v_started THEN ROLLBACK; END IF;
        RESIGNAL;
    END;

    IF @@autocommit <> 1 OR @@foreign_key_checks <> 1 OR @@unique_checks <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Use a clean autocommit session with integrity checks enabled';
    END IF;
    IF p_receipt_ref IS NULL OR CHAR_LENGTH(TRIM(p_receipt_ref)) = 0
       OR p_method IS NULL OR p_method NOT IN ('CASH', 'UPI', 'BANK_TRANSFER')
       OR p_amount IS NULL OR NOT REGEXP_LIKE(p_amount, '^[0-9]{1,14}([.][0-9]{1,2})?$') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid receipt, amount or payment method';
    END IF;
    SET v_amount = CAST(p_amount AS DECIMAL(16,2));
    IF v_amount <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Payment must be positive';
    END IF;

    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    SET v_started = TRUE;
    SELECT issued_on, posted_amount_inr INTO v_issued_on, v_bill_total
    FROM bill WHERE bill_id = p_bill_id FOR UPDATE;
    IF v_issued_on IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Bill is unavailable';
    END IF;
    SET v_posted_at = COALESCE(p_posted_at, UTC_TIMESTAMP(6));
    IF v_posted_at > UTC_TIMESTAMP(6) OR DATE(v_posted_at + INTERVAL 330 MINUTE) < v_issued_on THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Payment must be posted between issue and the current time';
    END IF;

    SET v_payment_id = (SELECT payment_id FROM payment WHERE receipt_ref = p_receipt_ref);
    IF v_payment_id IS NOT NULL THEN
        IF NOT EXISTS (
            SELECT 1 FROM payment WHERE payment_id = v_payment_id AND bill_id = p_bill_id
              AND amount_inr = v_amount AND method = p_method
              AND (p_posted_at IS NULL OR posted_at = p_posted_at)
        ) THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Receipt is already used for a different payment';
        END IF;
        SET v_replayed = TRUE;
    END IF;

    SELECT COALESCE(SUM(amount_inr), 0.00) INTO v_paid FROM payment WHERE bill_id = p_bill_id;
    IF NOT v_replayed THEN
        IF v_paid + v_amount > v_bill_total THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Payment exceeds the outstanding balance';
        END IF;
        INSERT INTO payment (bill_id, receipt_ref, amount_inr, posted_at, method)
        VALUES (p_bill_id, p_receipt_ref, v_amount, v_posted_at, p_method);
        SET v_payment_id = LAST_INSERT_ID();
        SET v_paid = v_paid + v_amount;
    END IF;
    COMMIT;
    SET v_started = FALSE;

    SELECT v_payment_id AS payment_id, v_replayed AS replayed,
           v_paid AS paid_inr, v_bill_total - v_paid AS outstanding_inr,
           CASE WHEN v_bill_total = v_paid THEN 'PAID'
                WHEN v_paid = 0 THEN 'UNPAID' ELSE 'PARTIALLY_PAID' END AS payment_status;
END$$

CREATE PROCEDURE file_complaint(
    IN p_consumer_id INT UNSIGNED, IN p_bill_id INT UNSIGNED,
    IN p_subject VARCHAR(120), IN p_description VARCHAR(1000)
)
    MODIFIES SQL DATA SQL SECURITY DEFINER
BEGIN
    DECLARE v_complaint_id INT UNSIGNED;
    DECLARE v_started BOOLEAN DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF v_started THEN ROLLBACK; END IF;
        RESIGNAL;
    END;

    IF @@autocommit <> 1 OR @@foreign_key_checks <> 1 OR @@unique_checks <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Use a clean autocommit session with integrity checks enabled';
    END IF;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    SET v_started = TRUE;
    IF p_bill_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM bill AS b JOIN meter AS m ON m.meter_id = b.meter_id
        WHERE b.bill_id = p_bill_id AND m.consumer_id = p_consumer_id
    ) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Bill is unavailable to this consumer';
    END IF;

    INSERT INTO complaint (general_consumer_id, bill_id, subject, description, opened_at)
    VALUES (IF(p_bill_id IS NULL, p_consumer_id, NULL), p_bill_id, p_subject, p_description, UTC_TIMESTAMP(6));
    SET v_complaint_id = LAST_INSERT_ID();
    COMMIT;
    SET v_started = FALSE;
    SELECT v_complaint_id AS complaint_id;
END$$

CREATE PROCEDURE transition_complaint(
    IN p_complaint_id INT UNSIGNED,
    IN p_expected VARCHAR(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin,
    IN p_status VARCHAR(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin,
    IN p_resolution_note VARCHAR(500)
)
    MODIFIES SQL DATA SQL SECURITY DEFINER
BEGIN
    DECLARE v_status VARCHAR(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;
    DECLARE v_started BOOLEAN DEFAULT FALSE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        IF v_started THEN ROLLBACK; END IF;
        RESIGNAL;
    END;

    IF @@autocommit <> 1 OR @@foreign_key_checks <> 1 OR @@unique_checks <> 1 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Use a clean autocommit session with integrity checks enabled';
    END IF;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    SET v_started = TRUE;
    SELECT status INTO v_status FROM complaint WHERE complaint_id = p_complaint_id FOR UPDATE;
    IF v_status IS NULL OR NOT (v_status <=> p_expected) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Complaint is unavailable or its state has changed';
    END IF;
    IF p_status IS NULL OR
       NOT ((v_status = 'OPEN' AND p_status IN ('IN_PROGRESS', 'RESOLVED'))
            OR (v_status = 'IN_PROGRESS' AND p_status = 'RESOLVED')) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid complaint transition';
    END IF;

    UPDATE complaint
    SET status = p_status, resolved_at = IF(p_status = 'RESOLVED', UTC_TIMESTAMP(6), NULL),
        resolution_note = p_resolution_note
    WHERE complaint_id = p_complaint_id;
    COMMIT;
    SET v_started = FALSE;
END$$

DELIMITER ;

-- 07  Canonical R4 sample data
-- VoltLedger V2 R4 canonical academic fixture. All identities are fictional.
-- Run on an empty approved V2 schema with both R3 migrations and stop-on-error enabled.
-- Fixture owner path: one DML transaction, deterministic IDs, and explicit UTC timestamps.
SELECT IF(
    DATABASE() IS NOT NULL
    AND SUBSTRING_INDEX(CURRENT_USER(), '@', 1) <> 'root'
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()) = 7,
    'R4_TARGET_OK', JSON_EXTRACT('R4 target or integrity settings rejected', '$')
) AS seed_target;
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION time_zone = '+00:00';
SET @vl_r4_lock = CONCAT('voltledger.tariff.', LEFT(SHA2(DATABASE(), 256), 46));
SELECT IF(GET_LOCK(@vl_r4_lock, 8) = 1, 'R4_LOCK_OK',
          JSON_EXTRACT('R4 fixture lock is busy', '$')) AS seed_lock;
START TRANSACTION;
SELECT IF(
    NOT EXISTS (SELECT 1 FROM consumer) AND NOT EXISTS (SELECT 1 FROM meter)
    AND NOT EXISTS (SELECT 1 FROM meter_reading) AND NOT EXISTS (SELECT 1 FROM tariff)
    AND NOT EXISTS (SELECT 1 FROM bill) AND NOT EXISTS (SELECT 1 FROM payment)
    AND NOT EXISTS (SELECT 1 FROM complaint),
    'R4_EMPTY_OK', JSON_EXTRACT('R4 fixture requires empty tables', '$')
) AS seed_emptiness;

INSERT INTO consumer (consumer_id, consumer_ref, full_name, contact_phone, contact_email, postal_address, status) VALUES
    (1, 'VL-R4-C001', 'Asha Varen', 'DEMO-PHONE-001', 'consumer01@voltledger.example.invalid', 'Sample Block A, Fictional Service Ward 01, Bengaluru', 'ACTIVE'),
    (2, 'VL-R4-C002', 'Mira Talek', 'DEMO-PHONE-002', 'consumer02@voltledger.example.invalid', 'Sample Block B, Fictional Service Ward 02, Bengaluru', 'ACTIVE'),
    (3, 'VL-R4-C003', 'Nikhil Anveth', 'DEMO-PHONE-003', 'consumer03@voltledger.example.invalid', 'Sample Block C, Fictional Service Ward 03, Bengaluru', 'ACTIVE'),
    (4, 'VL-R4-C004', 'Indu Senavir', 'DEMO-PHONE-004', 'consumer04@voltledger.example.invalid', 'Sample Block D, Fictional Service Ward 04, Bengaluru', 'ACTIVE'),
    (5, 'VL-R4-C005', 'Arun Nivale', 'DEMO-PHONE-005', 'consumer05@voltledger.example.invalid', 'Sample Block E, Fictional Service Ward 05, Bengaluru', 'ACTIVE'),
    (6, 'VL-R4-C006', 'Leela Oravin', 'DEMO-PHONE-006', 'consumer06@voltledger.example.invalid', 'Sample Block F, Fictional Service Ward 06, Bengaluru', 'ACTIVE'),
    (7, 'VL-R4-C007', 'Ravi Mahrel', 'DEMO-PHONE-007', 'consumer07@voltledger.example.invalid', 'Sample Block A, Fictional Service Ward 07, Bengaluru', 'ACTIVE'),
    (8, 'VL-R4-C008', 'Farah Venari', 'DEMO-PHONE-008', 'consumer08@voltledger.example.invalid', 'Sample Block B, Fictional Service Ward 08, Bengaluru', 'ACTIVE'),
    (9, 'VL-R4-C009', 'Devika Rahven', 'DEMO-PHONE-009', 'consumer09@voltledger.example.invalid', 'Sample Block C, Fictional Service Ward 09, Bengaluru', 'ACTIVE'),
    (10, 'VL-R4-C010', 'Sanjay Elorin', 'DEMO-PHONE-010', 'consumer10@voltledger.example.invalid', 'Sample Block D, Fictional Service Ward 10, Bengaluru', 'ACTIVE'),
    (11, 'VL-R4-C011', 'Nila Varnek', 'DEMO-PHONE-011', 'consumer11@voltledger.example.invalid', 'Sample Block E, Fictional Service Ward 11, Bengaluru', 'ACTIVE'),
    (12, 'VL-R4-C012', 'Kiran Tevani', 'DEMO-PHONE-012', 'consumer12@voltledger.example.invalid', 'Sample Block F, Fictional Service Ward 12, Bengaluru', 'ACTIVE'),
    (13, 'VL-R4-C013', 'Isha Kelvan', 'DEMO-PHONE-013', 'consumer13@voltledger.example.invalid', 'Sample Block A, Fictional Service Ward 13, Bengaluru', 'ACTIVE'),
    (14, 'VL-R4-C014', 'Aman Iveril', 'DEMO-PHONE-014', 'consumer14@voltledger.example.invalid', 'Sample Block B, Fictional Service Ward 14, Bengaluru', 'ACTIVE'),
    (15, 'VL-R4-C015', 'Cedar Sample Workshop', 'DEMO-PHONE-015', 'consumer15@voltledger.example.invalid', 'Sample Block C, Fictional Service Ward 15, Bengaluru', 'ACTIVE'),
    (16, 'VL-R4-C016', 'Blue Kite Sample Library', 'DEMO-PHONE-016', 'consumer16@voltledger.example.invalid', 'Sample Block D, Fictional Service Ward 16, Bengaluru', 'ACTIVE'),
    (17, 'VL-R4-C017', 'Orchid Sample Tailoring', 'DEMO-PHONE-017', 'consumer17@voltledger.example.invalid', 'Sample Block E, Fictional Service Ward 17, Bengaluru', 'ACTIVE'),
    (18, 'VL-R4-C018', 'Horizon Sample Reading Room', 'DEMO-PHONE-018', 'consumer18@voltledger.example.invalid', 'Sample Block F, Fictional Service Ward 18, Bengaluru', 'INACTIVE');

INSERT INTO meter (meter_id, consumer_id, meter_number, installed_on, status) VALUES
    (1, 1, 'VL-R4-M001', '2026-08-06', 'ACTIVE'),
    (2, 2, 'VL-R4-M002', '2026-08-07', 'ACTIVE'),
    (3, 3, 'VL-R4-M003', '2026-08-08', 'ACTIVE'),
    (4, 4, 'VL-R4-M004', '2026-08-09', 'ACTIVE'),
    (5, 5, 'VL-R4-M005', '2026-08-10', 'ACTIVE'),
    (6, 6, 'VL-R4-M006', '2026-08-11', 'ACTIVE'),
    (7, 7, 'VL-R4-M007', '2026-08-12', 'ACTIVE'),
    (8, 8, 'VL-R4-M008', '2026-08-13', 'ACTIVE'),
    (9, 9, 'VL-R4-M009', '2026-08-14', 'ACTIVE'),
    (10, 10, 'VL-R4-M010', '2026-08-15', 'ACTIVE'),
    (11, 11, 'VL-R4-M011', '2026-08-16', 'ACTIVE'),
    (12, 12, 'VL-R4-M012', '2026-08-17', 'ACTIVE'),
    (13, 13, 'VL-R4-M013', '2026-08-18', 'ACTIVE'),
    (14, 14, 'VL-R4-M014', '2026-08-19', 'ACTIVE'),
    (15, 15, 'VL-R4-M015', '2026-08-20', 'ACTIVE'),
    (16, 16, 'VL-R4-M016', '2026-08-21', 'ACTIVE'),
    (17, 17, 'VL-R4-M017', '2026-08-22', 'ACTIVE'),
    (18, 1, 'VL-R4-M018', '2026-08-23', 'ACTIVE'),
    (19, 3, 'VL-R4-M019', '2026-08-24', 'ACTIVE'),
    (20, 4, 'VL-R4-M020', '2026-08-25', 'ACTIVE'),
    (21, 7, 'VL-R4-M021', '2026-08-26', 'ACTIVE'),
    (22, 9, 'VL-R4-M022', '2026-08-27', 'ACTIVE'),
    (23, 12, 'VL-R4-M023', '2026-08-05', 'ACTIVE'),
    (24, 15, 'VL-R4-M024', '2026-08-06', 'RETIRED');

INSERT INTO meter_reading (meter_id, reading_month, cumulative_kwh, recorded_at) VALUES
    (1, '2026-09-01', 987.501, '2026-09-01 03:31:00.000000'),
    (1, '2026-10-01', 987.501, '2026-10-01 03:31:00.000000'),
    (1, '2026-11-01', 1170.626, '2026-11-01 03:31:00.000000'),
    (1, '2026-12-01', 1445.876, '2026-12-01 03:31:00.000000'),
    (2, '2026-09-01', 1125.002, '2026-09-01 04:32:00.000000'),
    (2, '2026-10-01', 1175.002, '2026-10-01 04:32:00.000000'),
    (2, '2026-11-01', 1247.052, '2026-11-01 04:32:00.000000'),
    (2, '2026-12-01', 1332.367, '2026-12-01 04:32:00.000000'),
    (3, '2026-09-01', 1262.503, '2026-09-01 05:33:00.000000'),
    (3, '2026-10-01', 1362.503, '2026-10-01 05:33:00.000000'),
    (3, '2026-11-01', 1515.503, '2026-11-01 05:33:00.000000'),
    (3, '2026-12-01', 1766.253, '2026-12-01 05:33:00.000000'),
    (4, '2026-09-01', 1400.004, '2026-09-01 02:34:00.000000'),
    (4, '2026-10-01', 1550.004, '2026-10-01 02:34:00.000000'),
    (4, '2026-11-01', 1782.154, '2026-11-01 02:34:00.000000'),
    (4, '2026-12-01', 2010.529, '2026-12-01 02:34:00.000000'),
    (5, '2026-09-01', 1537.505, '2026-09-01 03:35:00.000000'),
    (5, '2026-10-01', 1737.505, '2026-10-01 03:35:00.000000'),
    (5, '2026-11-01', 1943.255, '2026-11-01 03:35:00.000000'),
    (5, '2026-12-01', 2130.255, '2026-12-01 03:35:00.000000'),
    (6, '2026-09-01', 1675.006, '2026-09-01 04:36:00.000000'),
    (6, '2026-10-01', 1925.006, '2026-10-01 04:36:00.000000'),
    (6, '2026-11-01', 1925.006, '2026-11-01 04:36:00.000000'),
    (6, '2026-12-01', 1990.381, '2026-12-01 04:36:00.000000'),
    (7, '2026-09-01', 1812.500, '2026-09-01 05:37:00.000000'),
    (7, '2026-10-01', 2112.500, '2026-10-01 05:37:00.000000'),
    (7, '2026-11-01', 2243.620, '2026-11-01 05:37:00.000000'),
    (7, '2026-12-01', 2412.120, '2026-12-01 05:37:00.000000'),
    (8, '2026-09-01', 1950.001, '2026-09-01 02:38:00.000000'),
    (8, '2026-10-01', 2300.001, '2026-10-01 02:38:00.000000'),
    (8, '2026-11-01', 2694.201, '2026-11-01 02:38:00.000000'),
    (8, '2026-12-01', 3095.701, '2026-12-01 02:38:00.000000'),
    (9, '2026-09-01', 2087.502, '2026-09-01 03:39:00.000000'),
    (9, '2026-10-01', 2487.502, '2026-10-01 03:39:00.000000'),
    (9, '2026-11-01', 2997.802, '2026-11-01 03:39:00.000000'),
    (9, '2026-12-01', 3563.302, '2026-12-01 03:39:00.000000'),
    (10, '2026-09-01', 2225.003, '2026-09-01 04:40:00.000000'),
    (10, '2026-10-01', 2225.008, '2026-10-01 04:40:00.000000'),
    (10, '2026-11-01', 2251.833, '2026-11-01 04:40:00.000000'),
    (10, '2026-12-01', 2251.833, '2026-12-01 04:40:00.000000'),
    (11, '2026-09-01', 2362.504, '2026-09-01 05:41:00.000000'),
    (11, '2026-10-01', 2462.514, '2026-10-01 05:41:00.000000'),
    (11, '2026-11-01', 2556.764, '2026-11-01 05:41:00.000000'),
    (11, '2026-12-01', 2652.539, '2026-12-01 05:41:00.000000'),
    (12, '2026-09-01', 2500.005, '2026-09-01 02:42:00.000000'),
    (12, '2026-10-01', 2520.755, '2026-10-01 02:42:00.000000'),
    (12, '2026-11-01', 2600.755, '2026-11-01 02:42:00.000000'),
    (12, '2026-12-01', 2756.005, '2026-12-01 02:42:00.000000'),
    (13, '2026-09-01', 2637.506, '2026-09-01 03:43:00.000000'),
    (13, '2026-10-01', 3257.631, '2026-10-01 03:43:00.000000'),
    (13, '2026-11-01', 3901.756, '2026-11-01 03:43:00.000000'),
    (13, '2026-12-01', 4546.881, '2026-12-01 03:43:00.000000'),
    (14, '2026-09-01', 2775.000, '2026-09-01 04:44:00.000000'),
    (14, '2026-10-01', 3026.749, '2026-10-01 04:44:00.000000'),
    (14, '2026-11-01', 3305.359, '2026-11-01 04:44:00.000000'),
    (14, '2026-12-01', 3605.234, '2026-12-01 04:44:00.000000'),
    (15, '2026-09-01', 2912.501, '2026-09-01 05:45:00.000000'),
    (15, '2026-10-01', 2997.376, '2026-10-01 05:45:00.000000'),
    (15, '2026-11-01', 3177.525, '2026-11-01 05:45:00.000000'),
    (15, '2026-12-01', 3384.650, '2026-12-01 05:45:00.000000'),
    (16, '2026-09-01', 3050.002, '2026-09-01 02:46:00.000000'),
    (16, '2026-10-01', 3215.835, '2026-10-01 02:46:00.000000'),
    (16, '2026-11-01', 3267.085, '2026-11-01 02:46:00.000000'),
    (16, '2026-12-01', 3339.335, '2026-12-01 02:46:00.000000'),
    (17, '2026-09-01', 3187.503, '2026-09-01 03:47:00.000000'),
    (17, '2026-10-01', 3630.378, '2026-10-01 03:47:00.000000'),
    (17, '2026-11-01', 4095.453, '2026-11-01 03:47:00.000000'),
    (17, '2026-12-01', 4469.203, '2026-12-01 03:47:00.000000'),
    (18, '2026-09-01', 3325.004, '2026-09-01 04:48:00.000000'),
    (18, '2026-10-01', 3367.009, '2026-10-01 04:48:00.000000'),
    (18, '2026-11-01', 3570.144, '2026-11-01 04:48:00.000000'),
    (18, '2026-12-01', 3830.269, '2026-12-01 04:48:00.000000'),
    (19, '2026-09-01', 3462.505, '2026-09-01 05:49:00.000000'),
    (19, '2026-10-01', 3722.622, '2026-10-01 05:49:00.000000'),
    (19, '2026-11-01', 3898.732, '2026-11-01 05:49:00.000000'),
    (19, '2026-12-01', 4047.232, '2026-12-01 05:49:00.000000'),
    (20, '2026-09-01', 3600.006, '2026-09-01 02:50:00.000000'),
    (20, '2026-10-01', 3715.906, '2026-10-01 02:50:00.000000'),
    (20, '2026-11-01', 3935.356, '2026-11-01 02:50:00.000000'),
    (20, '2026-12-01', 4261.481, '2026-12-01 02:50:00.000000'),
    (21, '2026-09-01', 3737.500, '2026-09-01 03:51:00.000000'),
    (21, '2026-10-01', 3737.500, '2026-10-01 03:51:00.000000'),
    (21, '2026-11-01', 3830.635, '2026-11-01 03:51:00.000000'),
    (21, '2026-12-01', 3960.345, '2026-12-01 03:51:00.000000'),
    (22, '2026-09-01', 3875.001, '2026-09-01 04:52:00.000000'),
    (22, '2026-10-01', 4178.331, '2026-10-01 04:52:00.000000'),
    (22, '2026-11-01', 4523.446, '2026-11-01 04:52:00.000000'),
    (22, '2026-12-01', 4714.681, '2026-12-01 04:52:00.000000'),
    (23, '2026-09-01', 4012.502, '2026-09-01 05:53:00.000000'),
    (23, '2026-10-01', 4512.627, '2026-10-01 05:53:00.000000'),
    (23, '2026-11-01', 4622.622, '2026-11-01 05:53:00.000000'),
    (23, '2026-12-01', 4622.622, '2026-12-01 05:53:00.000000'),
    (24, '2026-09-01', 4150.003, '2026-09-01 02:54:00.000000'),
    (24, '2026-10-01', 4225.503, '2026-10-01 02:54:00.000000'),
    (24, '2026-11-01', 4225.503, '2026-11-01 02:54:00.000000'),
    (24, '2026-12-01', 4451.103, '2026-12-01 02:54:00.000000');

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (1, '2026-09-01', 0.000, 3.0000),
    (2, '2026-09-01', 100.000, 4.5000),
    (3, '2026-09-01', 200.000, 6.0000),
    (4, '2026-09-01', 300.000, 7.5000);

CALL assert_tariff_schedule('2026-09-01');

INSERT INTO bill (bill_id, meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES
    (1, 1, '2026-09-01', '2026-10-01', '2026-10-08', 0.00),
    (2, 2, '2026-09-01', '2026-10-02', '2026-10-14', 150.00),
    (3, 3, '2026-09-01', '2026-10-03', '2026-10-18', 300.00),
    (4, 4, '2026-09-01', '2026-10-01', '2026-10-06', 525.00),
    (5, 5, '2026-09-01', '2026-10-02', '2026-10-09', 750.00),
    (6, 6, '2026-09-01', '2026-10-03', '2026-10-15', 1050.00),
    (7, 7, '2026-09-01', '2026-10-01', '2026-10-16', 1350.00),
    (8, 8, '2026-09-01', '2026-10-02', '2026-10-07', 1725.00),
    (9, 9, '2026-09-01', '2026-10-03', '2026-10-10', 2100.00),
    (10, 10, '2026-09-01', '2026-10-01', '2026-10-13', 0.02),
    (11, 11, '2026-09-01', '2026-10-02', '2026-10-17', 300.05),
    (12, 12, '2026-09-01', '2026-10-03', '2026-10-08', 62.25),
    (13, 13, '2026-09-01', '2026-10-01', '2026-10-08', 3750.94),
    (14, 14, '2026-09-01', '2026-10-02', '2026-10-14', 1060.49),
    (15, 15, '2026-09-01', '2026-10-03', '2026-10-18', 254.63),
    (16, 16, '2026-09-01', '2026-10-01', '2026-10-06', 596.25),
    (17, 17, '2026-09-01', '2026-10-02', '2026-10-09', 2421.56),
    (18, 18, '2026-09-01', '2026-10-03', '2026-10-15', 126.02),
    (19, 19, '2026-09-01', '2026-10-01', '2026-10-16', 1110.70),
    (20, 20, '2026-09-01', '2026-10-02', '2026-10-07', 371.55),
    (21, 21, '2026-09-01', '2026-10-03', '2026-10-10', 0.00),
    (22, 22, '2026-09-01', '2026-10-01', '2026-10-13', 1374.98),
    (23, 23, '2026-09-01', '2026-10-02', '2026-10-17', 2850.94),
    (24, 24, '2026-09-01', '2026-10-03', '2026-10-08', 226.50);

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (5, '2026-10-01', 0.000, 3.1000),
    (6, '2026-10-01', 100.000, 4.6500),
    (7, '2026-10-01', 200.000, 6.2000),
    (8, '2026-10-01', 300.000, 7.7500);

CALL assert_tariff_schedule('2026-10-01');

INSERT INTO bill (bill_id, meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES
    (25, 1, '2026-10-01', '2026-11-01', '2026-11-13', 696.53),
    (26, 2, '2026-10-01', '2026-11-02', '2026-11-17', 223.36),
    (27, 3, '2026-10-01', '2026-11-03', '2026-11-08', 556.45),
    (28, 4, '2026-10-01', '2026-11-01', '2026-11-08', 974.33),
    (29, 5, '2026-10-01', '2026-11-02', '2026-11-14', 810.65),
    (30, 6, '2026-10-01', '2026-11-03', '2026-11-18', 0.00),
    (31, 7, '2026-10-01', '2026-11-01', '2026-11-06', 454.71),
    (32, 8, '2026-10-01', '2026-11-02', '2026-11-09', 2125.05),
    (33, 9, '2026-10-01', '2026-11-03', '2026-11-15', 3024.83),
    (34, 10, '2026-10-01', '2026-11-01', '2026-11-16', 83.16),
    (35, 11, '2026-10-01', '2026-11-02', '2026-11-07', 292.18),
    (36, 12, '2026-10-01', '2026-11-03', '2026-11-10', 248.00),
    (37, 13, '2026-10-01', '2026-11-01', '2026-11-13', 4061.97),
    (38, 14, '2026-10-01', '2026-11-02', '2026-11-17', 1262.38),
    (39, 15, '2026-10-01', '2026-11-03', '2026-11-08', 682.69),
    (40, 16, '2026-10-01', '2026-11-01', '2026-11-08', 158.88),
    (41, 17, '2026-10-01', '2026-11-02', '2026-11-14', 2674.33),
    (42, 18, '2026-10-01', '2026-11-03', '2026-11-18', 794.44),
    (43, 19, '2026-10-01', '2026-11-01', '2026-11-06', 663.91),
    (44, 20, '2026-10-01', '2026-11-02', '2026-11-09', 895.59),
    (45, 21, '2026-10-01', '2026-11-03', '2026-11-15', 288.72),
    (46, 22, '2026-10-01', '2026-11-01', '2026-11-16', 1744.64),
    (47, 23, '2026-10-01', '2026-11-02', '2026-11-07', 356.48),
    (48, 24, '2026-10-01', '2026-11-03', '2026-11-10', 0.00);

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (9, '2026-11-01', 0.000, 3.2000),
    (10, '2026-11-01', 100.000, 4.8000),
    (11, '2026-11-01', 200.000, 6.4000),
    (12, '2026-11-01', 300.000, 8.0000);

CALL assert_tariff_schedule('2026-11-01');

INSERT INTO bill (bill_id, meter_id, opening_month, issued_on, due_on, posted_amount_inr) VALUES
    (49, 1, '2026-11-01', '2026-12-01', '2026-12-16', 1281.60),
    (50, 2, '2026-11-01', '2026-12-02', '2026-12-07', 273.01),
    (51, 3, '2026-11-01', '2026-12-03', '2026-12-10', 1124.80),
    (52, 4, '2026-11-01', '2026-12-01', '2026-12-13', 981.60),
    (53, 5, '2026-11-01', '2026-12-02', '2026-12-17', 737.60),
    (54, 6, '2026-11-01', '2026-12-03', '2026-12-08', 209.20),
    (55, 7, '2026-11-01', '2026-12-01', '2026-12-08', 648.80),
    (56, 8, '2026-11-01', '2026-12-02', '2026-12-14', 2252.00),
    (57, 9, '2026-11-01', '2026-12-03', '2026-12-18', 3564.00),
    (58, 10, '2026-11-01', '2026-12-01', '2026-12-06', 0.00),
    (59, 11, '2026-11-01', '2026-12-02', '2026-12-09', 306.48),
    (60, 12, '2026-11-01', '2026-12-03', '2026-12-15', 585.20),
    (61, 13, '2026-11-01', '2026-12-01', '2026-12-16', 4201.00),
    (62, 14, '2026-11-01', '2026-12-02', '2026-12-07', 1439.20),
    (63, 15, '2026-11-01', '2026-12-03', '2026-12-10', 845.60),
    (64, 16, '2026-11-01', '2026-12-01', '2026-12-13', 231.20),
    (65, 17, '2026-11-01', '2026-12-02', '2026-12-17', 2030.00),
    (66, 18, '2026-11-01', '2026-12-03', '2026-12-08', 1184.80),
    (67, 19, '2026-11-01', '2026-12-01', '2026-12-08', 552.80),
    (68, 20, '2026-11-01', '2026-12-02', '2026-12-14', 1649.00),
    (69, 21, '2026-11-01', '2026-12-03', '2026-12-18', 462.61),
    (70, 22, '2026-11-01', '2026-12-01', '2026-12-06', 757.93),
    (71, 23, '2026-11-01', '2026-12-02', '2026-12-09', 0.00),
    (72, 24, '2026-11-01', '2026-12-03', '2026-12-15', 963.84);

SELECT 'TARIFF_BEFORE', b.bill_id, b.opening_month, (SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) FROM bill b ORDER BY b.bill_id;

SELECT IF(
    DATE '2027-01-01' > (SELECT MAX(effective_month) FROM tariff)
    AND DATE '2027-01-01' > (SELECT MAX(opening_month) FROM bill),
    'R4_APPEND_OK', JSON_EXTRACT('R4 later tariff cutoff rejected', '$')
) AS append_cutoff;

INSERT INTO tariff (tariff_id, effective_month, lower_kwh, rate_inr_per_kwh) VALUES
    (13, '2027-01-01', 0.000, 3.3500),
    (14, '2027-01-01', 100.000, 5.0000),
    (15, '2027-01-01', 200.000, 6.5500),
    (16, '2027-01-01', 300.000, 8.2000);

CALL assert_tariff_schedule('2027-01-01');

SELECT 'TARIFF_AFTER', b.bill_id, b.opening_month, (SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) FROM bill b ORDER BY b.bill_id;

INSERT INTO payment (payment_id, bill_id, receipt_ref, amount_inr, posted_at, method) VALUES
    (1, 2, 'VL-R4-R001', 150.00, '2026-10-09 03:30:00.000000', 'UPI'),
    (2, 3, 'VL-R4-R002', 300.00, '2026-10-06 04:31:00.000000', 'BANK_TRANSFER'),
    (3, 4, 'VL-R4-R003', 525.00, '2026-10-09 05:32:00.000000', 'CASH'),
    (4, 5, 'VL-R4-R004', 750.00, '2026-10-06 06:33:00.000000', 'UPI'),
    (5, 6, 'VL-R4-R005', 1050.00, '2026-10-12 07:34:00.000000', 'BANK_TRANSFER'),
    (6, 7, 'VL-R4-R006', 1350.00, '2026-10-06 08:35:00.000000', 'CASH'),
    (7, 8, 'VL-R4-R007', 1725.00, '2026-10-09 09:36:00.000000', 'UPI'),
    (8, 9, 'VL-R4-R008', 2100.00, '2026-10-09 10:30:00.000000', 'BANK_TRANSFER'),
    (9, 11, 'VL-R4-R009', 165.02, '2026-10-07 03:31:00.000000', 'CASH'),
    (10, 12, 'VL-R4-R010', 21.78, '2026-10-04 04:32:00.000000', 'UPI'),
    (11, 13, 'VL-R4-R011', 1687.92, '2026-10-09 05:33:00.000000', 'BANK_TRANSFER'),
    (12, 14, 'VL-R4-R012', 583.26, '2026-10-04 06:34:00.000000', 'CASH'),
    (13, 15, 'VL-R4-R013', 89.12, '2026-10-10 07:35:00.000000', 'UPI'),
    (14, 16, 'VL-R4-R014', 268.31, '2026-10-04 08:36:00.000000', 'BANK_TRANSFER'),
    (15, 17, 'VL-R4-R015', 807.18, '2026-10-03 09:30:00.000000', 'CASH'),
    (16, 17, 'VL-R4-R016', 1614.38, '2026-10-10 10:31:00.000000', 'UPI'),
    (17, 18, 'VL-R4-R017', 42.00, '2026-10-04 10:31:00.000000', 'UPI'),
    (18, 18, 'VL-R4-R018', 31.50, '2026-10-16 03:32:00.000000', 'BANK_TRANSFER'),
    (19, 31, 'VL-R4-R019', 454.71, '2026-11-06 04:41:00.000000', 'BANK_TRANSFER'),
    (20, 32, 'VL-R4-R020', 2125.05, '2026-11-03 05:42:00.000000', 'CASH'),
    (21, 33, 'VL-R4-R021', 3024.83, '2026-11-19 06:43:00.000000', 'UPI'),
    (22, 34, 'VL-R4-R022', 83.16, '2026-11-03 07:44:00.000000', 'BANK_TRANSFER'),
    (23, 35, 'VL-R4-R023', 292.18, '2026-11-07 08:45:00.000000', 'CASH'),
    (24, 36, 'VL-R4-R024', 248.00, '2026-11-06 09:46:00.000000', 'UPI'),
    (25, 37, 'VL-R4-R025', 4061.97, '2026-11-16 10:47:00.000000', 'BANK_TRANSFER'),
    (26, 38, 'VL-R4-R026', 1262.38, '2026-11-06 03:41:00.000000', 'CASH'),
    (27, 39, 'VL-R4-R027', 375.47, '2026-11-08 04:42:00.000000', 'UPI'),
    (28, 40, 'VL-R4-R028', 55.60, '2026-11-06 05:43:00.000000', 'BANK_TRANSFER'),
    (29, 41, 'VL-R4-R029', 1203.44, '2026-11-16 06:44:00.000000', 'CASH'),
    (30, 42, 'VL-R4-R030', 436.94, '2026-11-09 07:45:00.000000', 'UPI'),
    (31, 43, 'VL-R4-R031', 232.36, '2026-11-03 08:46:00.000000', 'BANK_TRANSFER'),
    (32, 44, 'VL-R4-R032', 403.01, '2026-11-09 09:47:00.000000', 'CASH'),
    (33, 45, 'VL-R4-R033', 96.24, '2026-11-04 10:41:00.000000', 'UPI'),
    (34, 45, 'VL-R4-R034', 192.48, '2026-11-16 03:42:00.000000', 'BANK_TRANSFER'),
    (35, 46, 'VL-R4-R035', 581.54, '2026-11-02 03:42:00.000000', 'BANK_TRANSFER'),
    (36, 46, 'VL-R4-R036', 436.16, '2026-11-17 04:43:00.000000', 'CASH'),
    (37, 60, 'VL-R4-R037', 585.20, '2026-12-06 05:52:00.000000', 'CASH'),
    (38, 61, 'VL-R4-R038', 4201.00, '2026-12-08 06:53:00.000000', 'UPI'),
    (39, 62, 'VL-R4-R039', 1439.20, '2026-12-06 07:54:00.000000', 'BANK_TRANSFER'),
    (40, 63, 'VL-R4-R040', 845.60, '2026-12-08 08:55:00.000000', 'CASH'),
    (41, 64, 'VL-R4-R041', 231.20, '2026-12-06 09:56:00.000000', 'UPI'),
    (42, 65, 'VL-R4-R042', 2030.00, '2026-12-03 10:57:00.000000', 'BANK_TRANSFER'),
    (43, 66, 'VL-R4-R043', 1184.80, '2026-12-08 03:58:00.000000', 'CASH'),
    (44, 67, 'VL-R4-R044', 552.80, '2026-12-03 04:52:00.000000', 'UPI'),
    (45, 68, 'VL-R4-R045', 906.95, '2026-12-08 05:53:00.000000', 'BANK_TRANSFER'),
    (46, 69, 'VL-R4-R046', 161.91, '2026-12-06 06:54:00.000000', 'CASH'),
    (47, 70, 'VL-R4-R047', 341.06, '2026-12-06 07:55:00.000000', 'UPI'),
    (48, 72, 'VL-R4-R048', 530.11, '2026-12-08 08:56:00.000000', 'BANK_TRANSFER'),
    (49, 49, 'VL-R4-R049', 448.56, '2026-12-04 09:57:00.000000', 'CASH'),
    (50, 50, 'VL-R4-R050', 122.85, '2026-12-07 10:58:00.000000', 'UPI'),
    (51, 51, 'VL-R4-R051', 374.93, '2026-12-04 03:52:00.000000', 'BANK_TRANSFER'),
    (52, 51, 'VL-R4-R052', 749.87, '2026-12-08 04:53:00.000000', 'CASH'),
    (53, 52, 'VL-R4-R053', 327.20, '2026-12-02 04:53:00.000000', 'CASH'),
    (54, 52, 'VL-R4-R054', 245.40, '2026-12-08 05:54:00.000000', 'UPI');

INSERT INTO complaint (complaint_id, general_consumer_id, bill_id, subject, description, opened_at, status, resolved_at, resolution_note) VALUES
    (1, 1, NULL, 'Contact delivery', 'Printed statements still arrive at the service address.', '2026-10-11 04:31:00.000000', 'OPEN', NULL, NULL),
    (2, 3, NULL, 'Register display', 'The display fades in the evening and is difficult to read.', '2026-10-16 04:32:00.000000', 'IN_PROGRESS', NULL, NULL),
    (3, 6, NULL, 'Basement cabinet', 'Confirm the safe inspection process for a shared meter cabinet.', '2026-10-21 04:33:00.000000', 'RESOLVED', '2026-10-23 08:30:00.000000', 'Explained the supervised cabinet inspection process.'),
    (4, 9, NULL, 'Voltage variation', 'Lights flicker when workshop equipment starts.', '2026-10-26 04:34:00.000000', 'OPEN', NULL, NULL),
    (5, 12, NULL, 'Mailing address', 'The consumer requested a record check before moving premises.', '2026-10-31 04:35:00.000000', 'RESOLVED', '2026-11-04 08:30:00.000000', 'Confirmed the recorded postal address with the consumer.'),
    (6, 14, NULL, 'Readout access', 'The meter is hard to reach during scheduled readings.', '2026-11-05 04:36:00.000000', 'IN_PROGRESS', NULL, NULL),
    (7, 1, NULL, 'Register summary', 'Requested an explanation of the cumulative register.', '2026-11-10 04:37:00.000000', 'RESOLVED', '2026-11-13 08:30:00.000000', 'Explained monthly boundaries and cumulative kWh.'),
    (8, 18, NULL, 'Connection enquiry', 'Requested information about a first meter installation.', '2026-11-15 04:38:00.000000', 'OPEN', NULL, NULL),
    (9, 7, NULL, 'Seasonal usage', 'Requested help comparing usage at two service points.', '2026-11-20 04:39:00.000000', 'IN_PROGRESS', NULL, NULL),
    (10, 15, NULL, 'Meter number', 'Asked which meter number belongs on maintenance forms.', '2026-11-25 04:40:00.000000', 'RESOLVED', '2026-11-28 08:30:00.000000', 'Provided the registered meter reference.'),
    (11, NULL, 1, 'Zero-charge statement', 'Requested confirmation that equal readings produce no charge.', '2026-10-03 04:41:00.000000', 'RESOLVED', '2026-10-07 08:30:00.000000', 'Matched equal readings and confirmed the zero balance.'),
    (12, NULL, 31, 'Usage increase', 'Requested a review of the opening and closing observations.', '2026-11-02 04:42:00.000000', 'OPEN', NULL, NULL),
    (13, NULL, 2, 'Settlement receipt', 'Requested confirmation of an instalment receipt.', '2026-10-04 04:43:00.000000', 'RESOLVED', '2026-10-07 08:30:00.000000', 'Checked the recorded receipt against the statement.'),
    (14, NULL, 66, 'Tariff breakdown', 'Asked for the use allocated to each progressive band.', '2026-12-04 04:44:00.000000', 'IN_PROGRESS', NULL, NULL),
    (15, NULL, 37, 'High workshop use', 'Asked for help understanding the highest consumption band.', '2026-11-03 04:45:00.000000', 'OPEN', NULL, NULL),
    (16, NULL, 10, 'Partial settlement', 'Requested the current balance after a part payment.', '2026-10-02 04:46:00.000000', 'IN_PROGRESS', NULL, NULL),
    (17, NULL, 11, 'Rounding question', 'Asked how fractional kWh charges are rounded.', '2026-10-04 04:47:00.000000', 'RESOLVED', '2026-10-08 08:30:00.000000', 'Confirmed that each slab is rounded to paise before summing.'),
    (18, NULL, 53, 'Due date check', 'Requested confirmation of the payment deadline on this bill.', '2026-12-03 04:48:00.000000', 'OPEN', NULL, NULL),
    (19, NULL, 36, 'Reading provenance', 'Requested a check of the two boundary readings used on the bill.', '2026-11-05 04:49:00.000000', 'RESOLVED', '2026-11-08 08:30:00.000000', 'Matched both monthly observations to the meter.'),
    (20, NULL, 70, 'Balance clarification', 'Asked whether the statement shows an outstanding balance.', '2026-12-02 04:50:00.000000', 'IN_PROGRESS', NULL, NULL);

COMMIT;
DO RELEASE_LOCK(@vl_r4_lock);
SELECT 'R4_SEED_COMMITTED';

-- 08  Read-only R4 sample-data and financial verification
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;
-- R4 read-only assertions. Run in the same consistent snapshot as the row export.
SET @vl_r4_as_of = DATE '2026-12-09';
SET @vl_r4_cutoff_utc = TIMESTAMP '2026-12-09 18:30:00';

SELECT 'COUNT', 'consumer', COUNT(*) FROM consumer
UNION ALL SELECT 'COUNT', 'meter', COUNT(*) FROM meter
UNION ALL SELECT 'COUNT', 'meter_reading', COUNT(*) FROM meter_reading
UNION ALL SELECT 'COUNT', 'tariff', COUNT(*) FROM tariff
UNION ALL SELECT 'COUNT', 'bill', COUNT(*) FROM bill
UNION ALL SELECT 'COUNT', 'payment', COUNT(*) FROM payment
UNION ALL SELECT 'COUNT', 'complaint', COUNT(*) FROM complaint;

SELECT 'ASSERT', 'pk_consumer', COUNT(*) - COUNT(DISTINCT consumer_id) FROM consumer
UNION ALL SELECT 'ASSERT', 'pk_meter', COUNT(*) - COUNT(DISTINCT meter_id) FROM meter
UNION ALL SELECT 'ASSERT', 'pk_meter_reading', COUNT(*) - COUNT(DISTINCT meter_id, reading_month) FROM meter_reading
UNION ALL SELECT 'ASSERT', 'pk_tariff', COUNT(*) - COUNT(DISTINCT tariff_id) FROM tariff
UNION ALL SELECT 'ASSERT', 'pk_bill', COUNT(*) - COUNT(DISTINCT bill_id) FROM bill
UNION ALL SELECT 'ASSERT', 'pk_payment', COUNT(*) - COUNT(DISTINCT payment_id) FROM payment
UNION ALL SELECT 'ASSERT', 'pk_complaint', COUNT(*) - COUNT(DISTINCT complaint_id) FROM complaint
UNION ALL SELECT 'ASSERT', 'ak_consumer_ref', COUNT(*) - COUNT(DISTINCT consumer_ref) FROM consumer
UNION ALL SELECT 'ASSERT', 'ak_meter_number', COUNT(*) - COUNT(DISTINCT meter_number) FROM meter
UNION ALL SELECT 'ASSERT', 'ak_tariff_breakpoint', COUNT(*) - COUNT(DISTINCT effective_month, lower_kwh) FROM tariff
UNION ALL SELECT 'ASSERT', 'ak_bill_opening', COUNT(*) - COUNT(DISTINCT meter_id, opening_month) FROM bill
UNION ALL SELECT 'ASSERT', 'ak_bill_closing', COUNT(*) - COUNT(DISTINCT meter_id, closing_month) FROM bill
UNION ALL SELECT 'ASSERT', 'ak_payment_receipt', COUNT(*) - COUNT(DISTINCT receipt_ref) FROM payment;

SELECT 'ASSERT', 'fk_meter_consumer', COUNT(*) FROM meter m
LEFT JOIN consumer c ON c.consumer_id = m.consumer_id WHERE c.consumer_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_reading_meter', COUNT(*) FROM meter_reading r
LEFT JOIN meter m ON m.meter_id = r.meter_id WHERE m.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_bill_meter', COUNT(*) FROM bill b
LEFT JOIN meter m ON m.meter_id = b.meter_id WHERE m.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_bill_opening', COUNT(*) FROM bill b
LEFT JOIN meter_reading r ON (r.meter_id, r.reading_month) = (b.meter_id, b.opening_month)
WHERE r.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_bill_closing', COUNT(*) FROM bill b
LEFT JOIN meter_reading r ON (r.meter_id, r.reading_month) = (b.meter_id, b.closing_month)
WHERE r.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_payment_bill', COUNT(*) FROM payment p
LEFT JOIN bill b ON b.bill_id = p.bill_id WHERE b.bill_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_complaint_consumer', COUNT(*) FROM complaint q
LEFT JOIN consumer c ON c.consumer_id = q.general_consumer_id
WHERE q.general_consumer_id IS NOT NULL AND c.consumer_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_complaint_bill', COUNT(*) FROM complaint q
LEFT JOIN bill b ON b.bill_id = q.bill_id WHERE q.bill_id IS NOT NULL AND b.bill_id IS NULL;

WITH observation_order AS (
    SELECT meter_id, reading_month, cumulative_kwh, recorded_at,
           LAG(cumulative_kwh) OVER (PARTITION BY meter_id ORDER BY reading_month) AS previous_kwh
    FROM meter_reading
), tariff_order AS (
    SELECT effective_month, lower_kwh, rate_inr_per_kwh,
           LAG(rate_inr_per_kwh) OVER (PARTITION BY effective_month ORDER BY lower_kwh) AS previous_rate
    FROM tariff
), schedules AS (
    SELECT effective_month, COUNT(*) AS bands, MIN(lower_kwh) AS first_lower,
           MIN(rate_inr_per_kwh) AS minimum_rate, MAX(rate_inr_per_kwh) AS maximum_rate,
           SUM(CASE WHEN rate_inr_per_kwh < previous_rate THEN 1 ELSE 0 END) AS drops
    FROM tariff_order GROUP BY effective_month
), owner_path AS (
    SELECT q.*, COALESCE(q.general_consumer_id, m.consumer_id) AS owner_id, b.issued_on
    FROM complaint q LEFT JOIN bill b ON b.bill_id = q.bill_id
    LEFT JOIN meter m ON m.meter_id = b.meter_id
)
SELECT 'ASSERT', 'reading_chronology', COUNT(*) FROM observation_order WHERE cumulative_kwh < previous_kwh
UNION ALL SELECT 'ASSERT', 'reading_month_and_cutoff', COUNT(*) FROM meter_reading
WHERE DAYOFMONTH(reading_month) <> 1 OR cumulative_kwh < 0 OR recorded_at >= @vl_r4_cutoff_utc
   OR DATE(recorded_at + INTERVAL 330 MINUTE) < reading_month
UNION ALL SELECT 'ASSERT', 'reading_installation', COUNT(*) FROM meter_reading r
JOIN meter m ON m.meter_id = r.meter_id WHERE r.reading_month < m.installed_on
UNION ALL SELECT 'ASSERT', 'reading_coverage', COUNT(*) FROM (
    SELECT m.meter_id FROM meter m LEFT JOIN meter_reading r ON r.meter_id = m.meter_id
    GROUP BY m.meter_id
    HAVING COUNT(r.reading_month) <> 4 OR MIN(r.reading_month) <> DATE '2026-09-01'
        OR MAX(r.reading_month) <> DATE '2026-12-01'
) AS missing
UNION ALL SELECT 'ASSERT', 'complete_progressive_schedules', COUNT(*) FROM schedules
WHERE DAYOFMONTH(effective_month) <> 1 OR bands <> 4 OR first_lower <> 0
   OR minimum_rate <= 0 OR minimum_rate = maximum_rate OR drops > 0
UNION ALL SELECT 'ASSERT', 'billing_period_coverage', COUNT(*) FROM (
    SELECT m.meter_id FROM meter m LEFT JOIN bill b ON b.meter_id = m.meter_id
    GROUP BY m.meter_id
    HAVING COUNT(b.opening_month) <> 3 OR MIN(b.opening_month) <> DATE '2026-09-01'
        OR MAX(b.opening_month) <> DATE '2026-11-01'
) AS missing
UNION ALL SELECT 'ASSERT', 'generated_closing_and_issue_dates', COUNT(*) FROM bill
WHERE closing_month <> DATE_ADD(opening_month, INTERVAL 1 MONTH)
   OR issued_on < closing_month OR issued_on > @vl_r4_as_of OR due_on <= issued_on
UNION ALL SELECT 'ASSERT', 'historical_tariff_month', COUNT(*) FROM bill b
WHERE NOT ((SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month)
           <=> b.opening_month)
UNION ALL SELECT 'ASSERT', 'payment_eligibility', COUNT(*) FROM payment p JOIN bill b ON b.bill_id = p.bill_id
WHERE p.amount_inr <= 0 OR p.posted_at >= @vl_r4_cutoff_utc
   OR DATE(p.posted_at + INTERVAL 330 MINUTE) < b.issued_on
UNION ALL SELECT 'ASSERT', 'complaint_ownership', COUNT(*) FROM owner_path q
LEFT JOIN consumer c ON c.consumer_id = q.owner_id
WHERE (q.general_consumer_id IS NULL) = (q.bill_id IS NULL) OR c.consumer_id IS NULL
UNION ALL SELECT 'ASSERT', 'complaint_resolution_and_dates', COUNT(*) FROM owner_path
WHERE opened_at >= @vl_r4_cutoff_utc
   OR (bill_id IS NOT NULL AND DATE(opened_at + INTERVAL 330 MINUTE) < issued_on)
   OR NOT (status IN ('OPEN', 'IN_PROGRESS') AND resolved_at IS NULL AND resolution_note IS NULL
           OR status = 'RESOLVED' AND resolved_at IS NOT NULL AND resolved_at >= opened_at
              AND resolved_at < @vl_r4_cutoff_utc AND resolution_note IS NOT NULL
              AND CHAR_LENGTH(TRIM(resolution_note)) > 0)
UNION ALL SELECT 'ASSERT', 'reserved_or_nonfixture_consumers', COUNT(*) FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001' OR consumer_ref NOT LIKE 'VL-R4-C%'
   OR contact_email NOT LIKE '%@voltledger.example.invalid' OR contact_email IS NULL
   OR contact_phone NOT LIKE 'DEMO-PHONE-%'
UNION ALL SELECT 'ASSERT', 'retired_meter_data_coverage', COUNT(*) FROM meter
WHERE status = 'RETIRED' AND meter_id <> 24;

-- Detail rows independently repriced by the verifier, with the rounded result for each slab.
WITH usage_input AS (
    SELECT b.bill_id, o.cumulative_kwh AS opening_kwh, c.cumulative_kwh AS closing_kwh,
           c.cumulative_kwh - o.cumulative_kwh AS used_kwh, b.posted_amount_inr,
           (SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) AS applied
    FROM bill b
    JOIN meter_reading o ON (o.meter_id, o.reading_month) = (b.meter_id, b.opening_month)
    JOIN meter_reading c ON (c.meter_id, c.reading_month) = (b.meter_id, b.closing_month)
), bands AS (
    SELECT effective_month, lower_kwh, rate_inr_per_kwh,
           LEAD(lower_kwh) OVER (PARTITION BY effective_month ORDER BY lower_kwh) AS upper_kwh
    FROM tariff
), allocations AS (
    SELECT u.*, s.lower_kwh, s.upper_kwh, s.rate_inr_per_kwh,
           GREATEST(0.000, LEAST(u.used_kwh, COALESCE(s.upper_kwh, u.used_kwh)) - s.lower_kwh) AS slab_kwh
    FROM usage_input u JOIN bands s ON s.effective_month = u.applied
)
SELECT 'SLAB', bill_id, applied, opening_kwh, closing_kwh, used_kwh,
       lower_kwh, upper_kwh, rate_inr_per_kwh, slab_kwh,
       ROUND(slab_kwh * rate_inr_per_kwh, 2), posted_amount_inr
FROM allocations ORDER BY bill_id, lower_kwh;

WITH receipts AS (
    SELECT bill_id, COUNT(*) AS receipt_count, SUM(amount_inr) AS paid
    FROM payment WHERE posted_at < @vl_r4_cutoff_utc GROUP BY bill_id
), ledger AS (
    SELECT b.bill_id, b.posted_amount_inr AS billed, b.due_on,
           c.cumulative_kwh - o.cumulative_kwh AS used_kwh,
           COALESCE(r.paid, 0.00) AS paid, COALESCE(r.receipt_count, 0) AS receipt_count,
           b.posted_amount_inr - COALESCE(r.paid, 0.00) AS outstanding
    FROM bill b
    JOIN meter_reading o ON (o.meter_id, o.reading_month) = (b.meter_id, b.opening_month)
    JOIN meter_reading c ON (c.meter_id, c.reading_month) = (b.meter_id, b.closing_month)
    LEFT JOIN receipts r ON r.bill_id = b.bill_id
    WHERE b.issued_on <= @vl_r4_as_of
)
SELECT 'METRIC', 'consumption_kwh', SUM(used_kwh) FROM ledger
UNION ALL SELECT 'METRIC', 'billed_inr', SUM(billed) FROM ledger
UNION ALL SELECT 'METRIC', 'paid_inr', SUM(paid) FROM ledger
UNION ALL SELECT 'METRIC', 'outstanding_inr', SUM(outstanding) FROM ledger
UNION ALL SELECT 'METRIC', 'collection_efficiency_pct', ROUND(100.0000 * SUM(paid) / NULLIF(SUM(billed), 0), 4) FROM ledger
UNION ALL SELECT 'METRIC', 'paid_positive_bills', COUNT(*) FROM ledger WHERE billed > 0 AND outstanding = 0
UNION ALL SELECT 'METRIC', 'partial_bills', COUNT(*) FROM ledger WHERE paid > 0 AND outstanding > 0
UNION ALL SELECT 'METRIC', 'unpaid_positive_bills', COUNT(*) FROM ledger WHERE billed > 0 AND paid = 0
UNION ALL SELECT 'METRIC', 'zero_value_bills', COUNT(*) FROM ledger WHERE billed = 0
UNION ALL SELECT 'METRIC', 'overdue_outstanding_bills', COUNT(*) FROM ledger WHERE outstanding > 0 AND due_on < @vl_r4_as_of
UNION ALL SELECT 'METRIC', 'multiple_payment_bills', COUNT(*) FROM ledger WHERE receipt_count > 1
UNION ALL SELECT 'METRIC', 'on_time_payments', COUNT(*) FROM payment p JOIN bill b ON b.bill_id = p.bill_id
WHERE p.posted_at < @vl_r4_cutoff_utc AND DATE(p.posted_at + INTERVAL 330 MINUTE) <= b.due_on
UNION ALL SELECT 'METRIC', 'late_payments', COUNT(*) FROM payment p JOIN bill b ON b.bill_id = p.bill_id
WHERE p.posted_at < @vl_r4_cutoff_utc AND DATE(p.posted_at + INTERVAL 330 MINUTE) > b.due_on
UNION ALL SELECT 'ASSERT', 'no_overpayment_or_zero_bill_receipts', COUNT(*) FROM ledger
WHERE billed < paid OR (billed = 0 AND receipt_count > 0)
UNION ALL SELECT 'ASSERT', 'sql_ledger_reconciles', IF(SUM(billed) = SUM(paid) + SUM(outstanding), 0, 1) FROM ledger;
ROLLBACK;

-- 09  Assessed Q01-Q03 | Transaction-safe INSERT, UPDATE and DELETE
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

-- 10  Assessed Q04-Q08 | Joins, subqueries and aggregate reports
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;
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
ROLLBACK;

-- 11  O01 | Compare actual optimizer plans and results
-- O01 | Collections on 19 November 2026, Asia/Kolkata.
-- Run this same aggregate before and after the temporary index.

-- R6 observed ALL (54 access rows) and range (1 access row). The plans
-- below are the fresh observations on this evaluation schema.

SELECT 'O01_BEFORE' AS r9_step;
ANALYZE NO_WRITE_TO_BINLOG TABLE payment;
SHOW INDEX FROM payment;
EXPLAIN FORMAT=TRADITIONAL SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
EXPLAIN ANALYZE SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
INTO @r9_before_count, @r9_before_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
SELECT @r9_before_count AS payment_count, @r9_before_inr AS total_collected_inr;
SELECT receipt_ref, posted_at, amount_inr FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00'
ORDER BY posted_at, receipt_ref;

-- Run after the baseline on the isolated experiment target.
CREATE INDEX ix_payment_posted_at ON payment (posted_at);

SELECT 'O01_AFTER' AS r9_step;
ANALYZE NO_WRITE_TO_BINLOG TABLE payment;
SHOW INDEX FROM payment;
EXPLAIN FORMAT=TRADITIONAL SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
EXPLAIN ANALYZE SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
INTO @r9_after_count, @r9_after_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
SELECT @r9_after_count AS payment_count, @r9_after_inr AS total_collected_inr;
SELECT receipt_ref, posted_at, amount_inr FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00'
ORDER BY posted_at, receipt_ref;

SELECT @r9_before_count AS before_count, @r9_after_count AS after_count,
       @r9_before_inr AS before_total_inr, @r9_after_inr AS after_total_inr,
       IF(@r9_before_count = @r9_after_count AND @r9_before_inr <=> @r9_after_inr,
          'MATCH', 'DIFFERENT') AS result_parity;

-- 12  Remove the trial index and verify cleanup
-- Run after the indexed phase, including after an interrupted comparison.
DROP INDEX ix_payment_posted_at ON payment;

SHOW INDEX FROM payment;

SELECT COUNT(DISTINCT TABLE_NAME, INDEX_NAME),
       COUNT(DISTINCT CASE WHEN NON_UNIQUE = 0 THEN TABLE_NAME END,
                      CASE WHEN NON_UNIQUE = 0 THEN INDEX_NAME END),
       COUNT(CASE WHEN INDEX_NAME = 'ix_payment_posted_at' THEN 1 END)
INTO @r9_indexes, @r9_unique_indexes, @r9_trial_entries
FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = DATABASE();

SELECT @r9_indexes AS original_indexes, @r9_unique_indexes AS unique_indexes,
       @r9_trial_entries AS remaining_trial_index_entries,
       (SELECT COUNT(*) FROM consumer WHERE consumer_ref = 'VL-R5-CRUD-001') AS remaining_demo_consumers;

SELECT IF(
    @r9_indexes = 17 AND @r9_unique_indexes = 13 AND @r9_trial_entries = 0
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1
    AND (SELECT COUNT(*) FROM consumer) = 18
    AND (SELECT COUNT(*) FROM meter) = 24
    AND (SELECT COUNT(*) FROM meter_reading) = 96
    AND (SELECT COUNT(*) FROM tariff) = 16
    AND (SELECT COUNT(*) FROM bill) = 72
    AND (SELECT COUNT(*) FROM payment) = 54
    AND (SELECT COUNT(*) FROM complaint) = 20
    AND NOT EXISTS (SELECT 1 FROM consumer WHERE consumer_ref = 'VL-R5-CRUD-001')
    AND @r5_inserted_rows = 1 AND @r5_deleted_rows = 1
    AND @r9_before_count = 1 AND @r9_after_count = 1
    AND @r9_before_inr = 3024.83 AND @r9_after_inr = 3024.83,
    'PASS', JSON_EXTRACT('R9 final verification failed', '$')
) AS final_verification;
