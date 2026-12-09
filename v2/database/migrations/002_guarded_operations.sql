-- VoltLedger V2. Run as the schema owner after 001_initial_schema.sql.
SELECT IF(
    DATABASE() IN ('voltledger_v2_test', 'voltledger_v2')
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()
         AND TABLE_TYPE = 'BASE TABLE'
         AND TABLE_NAME IN ('consumer', 'meter', 'meter_reading', 'tariff', 'bill', 'payment', 'complaint')) = 7
    AND (SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()) = 7
    AND NOT EXISTS (SELECT 1 FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE())
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1,
    'V2 routine target verified',
    JSON_EXTRACT('R3 requires the seven V2 tables and an empty routine catalog', '$')
) AS preflight;

SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION time_zone = '+00:00';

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
