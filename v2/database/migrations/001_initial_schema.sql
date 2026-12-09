-- VoltLedger V2. Select an empty voltledger_v2_test or voltledger_v2 schema first.
-- Run with the mysql client in stop-on-error mode. MySQL table DDL commits implicitly.
SELECT IF(
    DATABASE() IN ('voltledger_v2_test', 'voltledger_v2')
    AND NOT EXISTS (SELECT 1 FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE())
    AND NOT EXISTS (SELECT 1 FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE())
    AND @@SESSION.foreign_key_checks = 1 AND @@SESSION.unique_checks = 1,
    'V2 migration target verified',
    JSON_EXTRACT('R3 requires an empty V2 target with FK and unique checks enabled', '$')
) AS preflight;

SET SESSION sql_mode = 'STRICT_TRANS_TABLES,ONLY_FULL_GROUP_BY,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION time_zone = '+00:00';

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
