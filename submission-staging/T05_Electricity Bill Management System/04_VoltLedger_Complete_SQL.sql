-- ============================================================================
-- Section 01 | Project and execution information
-- ============================================================================
-- Electricity Bill Management System | VoltLedger
-- Database Management Systems (1BCS303) | Intermediate database submission
-- Server baseline: MySQL 8.4.13, InnoDB, utf8mb4.
--
-- Start a new connection with a non-root account scoped to a NEW, EMPTY
-- schema. Select that schema before running the whole file in order.
-- The SQL requires SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX and
-- REFERENCES in the chosen schema. An administrator provisions it separately.
--
-- Workbench: set the empty schema as default, open this file and enable
-- Run > Stop on Error. Run the entire file in that one connection.
-- CLI: select the empty database using --database, then feed this file on
-- standard input. Use the default stop-on-error behavior without --force.
--
-- This is a fresh install and demonstration script. A second run against the
-- same populated schema is rejected. On any error, stop. DDL implicitly
-- commits, so a failed run can leave created objects in the disposable target.
-- The final result is 13 relations, 88 logical columns and 532 records.
-- Consumers, tariff values and all history are synthetic academic data.
-- Verifier fixtures are inert test bytes. They are not database credentials.
-- DATETIME values use UTC. Business months and dates use Asia/Kolkata.

-- Reject a missing, protected or nonempty selected schema before any DDL.
SET @d9_preflight = CASE
    WHEN DATABASE() IS NULL THEN 'STOP: select an empty schema'
    WHEN LOWER(DATABASE()) IN (
        'voltledger', 'voltledger_test', 'mysql', 'sys', 'information_schema', 'performance_schema'
    ) THEN 'STOP: select a separate replay schema'
    WHEN EXISTS (
        SELECT 1 FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()
    ) THEN 'STOP: the selected schema already contains tables or views'
    ELSE 'READY'
END;

SELECT DATABASE() AS selected_schema, VERSION() AS server_version, @d9_preflight AS replay_preflight;

-- The invalid JSON on a rejected target raises an error in a fail-fast client.
SELECT JSON_UNQUOTE(JSON_EXTRACT(
    IF(@d9_preflight = 'READY', '"READY"', 'D9_PREFLIGHT_REJECTED'), '$'
)) AS preflight_gate;

-- ============================================================================
-- Section 02 | Session configuration
-- ============================================================================
SET NAMES utf8mb4 COLLATE utf8mb4_0900_ai_ci;
SET SESSION autocommit = 1;
SET SESSION time_zone = '+00:00';
SET SESSION foreign_key_checks = 1;
SET SESSION unique_checks = 1;
SET SESSION sql_mode = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

SELECT @@SESSION.time_zone AS session_time_zone,
       @@SESSION.foreign_key_checks AS foreign_key_checks,
       @@SESSION.sql_mode AS session_sql_mode;

-- ============================================================================
-- Section 03 | Physical schema
-- ============================================================================
-- VoltLedger initial schema for MySQL 8.4. Select an empty authorized schema
-- before running. DDL commits statement by statement. Each FK uses immediate
-- restrictive NO ACTION. The four functional key parts are engine-managed.
SET SESSION time_zone = '+00:00';

CREATE TABLE consumers (
    consumer_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    consumer_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    display_name VARCHAR(120) NOT NULL,
    contact_phone VARCHAR(25) NULL DEFAULT NULL,
    operational_state VARCHAR(11) COLLATE utf8mb4_0900_bin NOT NULL DEFAULT 'ACTIVE',
    PRIMARY KEY (consumer_id),
    UNIQUE KEY uq_consumers_ref (consumer_ref),
    CONSTRAINT ck_consumers_state CHECK (operational_state IN ('ACTIVE', 'DEACTIVATED')),
    CONSTRAINT ck_consumers_identity CHECK (
        CHAR_LENGTH(TRIM(consumer_ref)) > 0 AND consumer_ref = TRIM(consumer_ref)
        AND CHAR_LENGTH(TRIM(display_name)) > 0 AND display_name = TRIM(display_name)
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE user_accounts (
    account_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    account_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    login_email VARCHAR(254) COLLATE utf8mb4_0900_bin NOT NULL,
    credential_verifier VARBINARY(255) NOT NULL,
    consumer_id BIGINT UNSIGNED NULL DEFAULT NULL,
    access_state VARCHAR(8) COLLATE utf8mb4_0900_bin NOT NULL DEFAULT 'ENABLED',
    PRIMARY KEY (account_id),
    UNIQUE KEY uq_accounts_ref (account_ref),
    UNIQUE KEY uq_accounts_login (login_email),
    UNIQUE KEY uq_accounts_consumer (consumer_id),
    CONSTRAINT fk_accounts_consumer FOREIGN KEY (consumer_id)
        REFERENCES consumers (consumer_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_accounts_state CHECK (access_state IN ('ENABLED', 'DISABLED')),
    CONSTRAINT ck_accounts_identity CHECK (
        CHAR_LENGTH(TRIM(account_ref)) > 0 AND account_ref = TRIM(account_ref)
        AND CHAR_LENGTH(TRIM(login_email)) > 0 AND login_email = TRIM(login_email)
        AND OCTET_LENGTH(credential_verifier) > 0
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE enrollment_invitations (
    invitation_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    invitation_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    consumer_id BIGINT UNSIGNED NOT NULL,
    issuer_account_id BIGINT UNSIGNED NOT NULL,
    intended_login_email VARCHAR(254) COLLATE utf8mb4_0900_bin NOT NULL,
    token_verifier BINARY(32) NULL DEFAULT NULL,
    issued_at DATETIME(6) NOT NULL,
    revoked_at DATETIME(6) NULL DEFAULT NULL,
    redeemed_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (invitation_id),
    UNIQUE KEY uq_invites_ref (invitation_ref),
    UNIQUE KEY uq_invites_verifier (token_verifier),
    UNIQUE KEY uq_invites_redeemed_consumer ((IF(redeemed_at IS NOT NULL, consumer_id, NULL))),
    KEY ix_invites_consumer_issued (consumer_id, issued_at),
    KEY ix_invites_issuer (issuer_account_id),
    CONSTRAINT fk_invites_consumer FOREIGN KEY (consumer_id)
        REFERENCES consumers (consumer_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_invites_issuer FOREIGN KEY (issuer_account_id)
        REFERENCES user_accounts (account_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_invites_outcome CHECK (
        (revoked_at IS NULL OR redeemed_at IS NULL)
        AND (revoked_at IS NULL OR revoked_at >= issued_at)
        AND (redeemed_at IS NULL OR (
            redeemed_at >= issued_at AND redeemed_at < issued_at + INTERVAL 24 HOUR
        ))
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE meters (
    meter_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    serial_number VARCHAR(64) COLLATE utf8mb4_0900_bin NOT NULL,
    consumer_id BIGINT UNSIGNED NOT NULL,
    predecessor_meter_id BIGINT UNSIGNED NULL DEFAULT NULL,
    commissioned_from DATE NULL DEFAULT NULL,
    retired_on DATE NULL DEFAULT NULL,
    PRIMARY KEY (meter_id),
    UNIQUE KEY uq_meters_serial (serial_number),
    UNIQUE KEY uq_meters_predecessor (predecessor_meter_id),
    KEY ix_meters_consumer (consumer_id),
    CONSTRAINT fk_meters_consumer FOREIGN KEY (consumer_id)
        REFERENCES consumers (consumer_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_meters_predecessor FOREIGN KEY (predecessor_meter_id)
        REFERENCES meters (meter_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_meters_service_dates CHECK (
        (commissioned_from IS NULL AND retired_on IS NULL AND predecessor_meter_id IS NULL)
        OR (commissioned_from IS NOT NULL AND DAYOFMONTH(commissioned_from) = 1
            AND (retired_on IS NULL OR (DAYOFMONTH(retired_on) = 1 AND retired_on > commissioned_from)))
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE meter_readings (
    reading_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    meter_id BIGINT UNSIGNED NOT NULL,
    slot_month DATE NOT NULL,
    reading_kind VARCHAR(8) COLLATE utf8mb4_0900_bin NOT NULL,
    cumulative_kwh DECIMAL(12,3) NOT NULL,
    recorded_at DATETIME(6) NOT NULL,
    PRIMARY KEY (reading_id),
    UNIQUE KEY uq_readings_slot (meter_id, slot_month, reading_kind),
    UNIQUE KEY uq_readings_baseline ((IF(reading_kind = 'BASELINE', meter_id, NULL))),
    CONSTRAINT fk_readings_meter FOREIGN KEY (meter_id)
        REFERENCES meters (meter_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_readings_slot CHECK (
        reading_kind IN ('BASELINE', 'CLOSING') AND DAYOFMONTH(slot_month) = 1
    ),
    CONSTRAINT ck_readings_nonnegative CHECK (cumulative_kwh >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE tariff_versions (
    tariff_version_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    version_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    version_name VARCHAR(120) NOT NULL,
    effective_month DATE NULL DEFAULT NULL,
    configured_fixed_inr DECIMAL(12,2) NULL DEFAULT NULL,
    published_at DATETIME(6) NULL DEFAULT NULL,
    PRIMARY KEY (tariff_version_id),
    UNIQUE KEY uq_tariff_versions_ref (version_ref),
    UNIQUE KEY uq_tariff_versions_published_month ((IF(published_at IS NOT NULL, effective_month, NULL))),
    CONSTRAINT ck_tariff_versions_draft_fields CHECK (
        (effective_month IS NULL OR DAYOFMONTH(effective_month) = 1)
        AND (configured_fixed_inr IS NULL OR configured_fixed_inr >= 0)
    ),
    CONSTRAINT ck_tariff_versions_publish_ready CHECK (
        published_at IS NULL OR (effective_month IS NOT NULL AND configured_fixed_inr IS NOT NULL)
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE tariff_slabs (
    slab_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    tariff_version_id BIGINT UNSIGNED NOT NULL,
    slab_no BIGINT UNSIGNED NOT NULL,
    lower_kwh DECIMAL(12,3) NOT NULL,
    upper_kwh DECIMAL(12,3) NULL DEFAULT NULL,
    rate_inr_per_kwh DECIMAL(8,4) NOT NULL,
    PRIMARY KEY (slab_id),
    UNIQUE KEY uq_tariff_slabs_ordinal (tariff_version_id, slab_no),
    CONSTRAINT fk_slabs_version FOREIGN KEY (tariff_version_id)
        REFERENCES tariff_versions (tariff_version_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    -- Publication checks the full ordered set, including its sole open band.
    CONSTRAINT ck_tariff_slabs_band CHECK (
        slab_no > 0 AND lower_kwh >= 0 AND rate_inr_per_kwh >= 0
        AND (upper_kwh IS NULL OR upper_kwh > lower_kwh)
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE bills (
    bill_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    meter_id BIGINT UNSIGNED NOT NULL,
    billing_month DATE NOT NULL,
    opening_reading_id BIGINT UNSIGNED NOT NULL,
    closing_reading_id BIGINT UNSIGNED NOT NULL,
    tariff_version_id BIGINT UNSIGNED NOT NULL,
    due_date DATE NOT NULL,
    posted_total_inr DECIMAL(16,2) NOT NULL,
    PRIMARY KEY (bill_id),
    UNIQUE KEY uq_bills_ref (bill_ref),
    UNIQUE KEY uq_bills_meter_month (meter_id, billing_month),
    UNIQUE KEY uq_bills_opening (opening_reading_id),
    UNIQUE KEY uq_bills_closing (closing_reading_id),
    KEY ix_bills_version (tariff_version_id),
    CONSTRAINT fk_bills_meter FOREIGN KEY (meter_id)
        REFERENCES meters (meter_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_bills_opening FOREIGN KEY (opening_reading_id)
        REFERENCES meter_readings (reading_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_bills_closing FOREIGN KEY (closing_reading_id)
        REFERENCES meter_readings (reading_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_bills_version FOREIGN KEY (tariff_version_id)
        REFERENCES tariff_versions (tariff_version_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_bills_distinct_inputs CHECK (opening_reading_id <> closing_reading_id),
    CONSTRAINT ck_bills_month_total CHECK (DAYOFMONTH(billing_month) = 1 AND posted_total_inr >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE bill_items (
    bill_id BIGINT UNSIGNED NOT NULL,
    line_no BIGINT UNSIGNED NOT NULL,
    slab_id BIGINT UNSIGNED NULL DEFAULT NULL,
    posted_line_inr DECIMAL(16,2) NOT NULL,
    PRIMARY KEY (bill_id, line_no),
    UNIQUE KEY uq_bill_items_slab (bill_id, slab_id),
    UNIQUE KEY uq_bill_items_fixed ((IF(slab_id IS NULL, bill_id, NULL))),
    KEY ix_items_slab (slab_id),
    CONSTRAINT fk_items_bill FOREIGN KEY (bill_id)
        REFERENCES bills (bill_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_items_slab FOREIGN KEY (slab_id)
        REFERENCES tariff_slabs (slab_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_bill_items_amount CHECK (line_no > 0 AND posted_line_inr >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE payments (
    payment_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    payment_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    receipt_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    bill_id BIGINT UNSIGNED NOT NULL,
    initiator_account_id BIGINT UNSIGNED NOT NULL,
    request_token VARBINARY(128) NOT NULL,
    posted_inr DECIMAL(16,2) NOT NULL,
    posted_at DATETIME(6) NOT NULL,
    PRIMARY KEY (payment_id),
    UNIQUE KEY uq_payments_ref (payment_ref),
    UNIQUE KEY uq_payments_receipt (receipt_ref),
    UNIQUE KEY uq_payments_actor_token (initiator_account_id, request_token),
    KEY ix_payments_bill_posted (bill_id, posted_at),
    CONSTRAINT fk_payments_bill FOREIGN KEY (bill_id)
        REFERENCES bills (bill_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_payments_initiator FOREIGN KEY (initiator_account_id)
        REFERENCES user_accounts (account_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_payments_positive CHECK (posted_inr > 0),
    CONSTRAINT ck_payments_token_nonempty CHECK (OCTET_LENGTH(request_token) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE complaints (
    complaint_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    complaint_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    general_consumer_id BIGINT UNSIGNED NULL DEFAULT NULL,
    context_bill_id BIGINT UNSIGNED NULL DEFAULT NULL,
    context_meter_id BIGINT UNSIGNED NULL DEFAULT NULL,
    subject VARCHAR(120) NOT NULL,
    description VARCHAR(1000) NOT NULL,
    PRIMARY KEY (complaint_id),
    UNIQUE KEY uq_complaints_ref (complaint_ref),
    KEY ix_complaints_general (general_consumer_id),
    KEY ix_complaints_bill (context_bill_id),
    KEY ix_complaints_meter (context_meter_id),
    CONSTRAINT fk_complaints_general FOREIGN KEY (general_consumer_id)
        REFERENCES consumers (consumer_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_complaints_bill FOREIGN KEY (context_bill_id)
        REFERENCES bills (bill_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_complaints_meter FOREIGN KEY (context_meter_id)
        REFERENCES meters (meter_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_complaints_subject_path CHECK (
        (general_consumer_id IS NOT NULL) + (context_bill_id IS NOT NULL)
        + (context_meter_id IS NOT NULL) = 1
    ),
    CONSTRAINT ck_complaints_text CHECK (
        CHAR_LENGTH(TRIM(subject)) > 0 AND CHAR_LENGTH(TRIM(description)) > 0
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE complaint_events (
    complaint_id BIGINT UNSIGNED NOT NULL,
    event_seq BIGINT UNSIGNED NOT NULL,
    actor_account_id BIGINT UNSIGNED NOT NULL,
    new_status VARCHAR(11) COLLATE utf8mb4_0900_bin NOT NULL,
    event_at DATETIME(6) NOT NULL,
    event_note VARCHAR(1000) NULL DEFAULT NULL,
    note_visibility VARCHAR(8) COLLATE utf8mb4_0900_bin NULL DEFAULT NULL,
    PRIMARY KEY (complaint_id, event_seq),
    KEY ix_events_actor (actor_account_id),
    CONSTRAINT fk_events_complaint FOREIGN KEY (complaint_id)
        REFERENCES complaints (complaint_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT fk_events_actor FOREIGN KEY (actor_account_id)
        REFERENCES user_accounts (account_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_complaint_events_state CHECK (
        (event_seq = 1 AND new_status = 'OPEN')
        OR (event_seq > 1 AND new_status IN ('IN_PROGRESS', 'RESOLVED', 'CLOSED'))
    ),
    CONSTRAINT ck_complaint_events_note CHECK (
        ((event_note IS NULL AND note_visibility IS NULL)
            OR (event_note IS NOT NULL AND CHAR_LENGTH(TRIM(event_note)) > 0
                AND note_visibility IS NOT NULL AND note_visibility IN ('CONSUMER', 'INTERNAL')))
        AND (new_status <> 'RESOLVED'
            OR (event_note IS NOT NULL AND note_visibility IS NOT NULL AND note_visibility = 'CONSUMER'))
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE audit_events (
    audit_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    audit_ref VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    actor_account_id BIGINT UNSIGNED NOT NULL,
    action_code VARCHAR(32) COLLATE utf8mb4_0900_bin NOT NULL,
    occurred_at DATETIME(6) NOT NULL,
    target_kind VARCHAR(24) COLLATE utf8mb4_0900_bin NOT NULL,
    target_ref VARCHAR(160) COLLATE utf8mb4_0900_bin NOT NULL,
    reason VARCHAR(1000) NULL DEFAULT NULL,
    safe_change_summary VARCHAR(1000) NULL DEFAULT NULL,
    PRIMARY KEY (audit_id),
    UNIQUE KEY uq_audit_events_ref (audit_ref),
    KEY ix_audit_actor_occurred (actor_account_id, occurred_at),
    CONSTRAINT fk_audit_actor FOREIGN KEY (actor_account_id)
        REFERENCES user_accounts (account_id) ON DELETE NO ACTION ON UPDATE NO ACTION,
    CONSTRAINT ck_audit_events_descriptor_nonempty CHECK (
        CHAR_LENGTH(TRIM(action_code)) > 0 AND CHAR_LENGTH(TRIM(target_kind)) > 0
        AND CHAR_LENGTH(TRIM(target_ref)) > 0
    )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- ============================================================================
-- Section 04 | Synthetic dataset
-- ============================================================================
-- VoltLedger D4 portable historical fixture. Generated by generate_demo_data.py.
-- Select the approved empty InnoDB schema first. Use a fail-fast batch client.
-- Reserved D5 consumer reference: CV-D5-CRUD. Evaluation date: 2026-12-06 Asia/Kolkata.
-- Demo account and invitation verifiers are unusable fixtures; no passwords are included.
SET SESSION time_zone = '+00:00';
START TRANSACTION;

INSERT INTO consumers (consumer_id, consumer_ref, display_name, contact_phone, operational_state) VALUES
    (1, 'CV-D4-001', 'Mira Devane', NULL, 'ACTIVE'),
    (2, 'CV-D4-002', 'Rohan Talre', NULL, 'ACTIVE'),
    (3, 'CV-D4-003', 'Tanvi Velur', NULL, 'ACTIVE'),
    (4, 'CV-D4-004', 'Ishan Kaveri', NULL, 'ACTIVE'),
    (5, 'CV-D4-005', 'Nila Bendre', NULL, 'ACTIVE'),
    (6, 'CV-D4-006', 'Sahil Miren', NULL, 'ACTIVE'),
    (7, 'CV-D4-007', 'Diya Norle', NULL, 'ACTIVE'),
    (8, 'CV-D4-008', 'Arav Deyal', NULL, 'ACTIVE'),
    (9, 'CV-D4-009', 'Kavya Selan', NULL, 'ACTIVE'),
    (10, 'CV-D4-010', 'Veer Parnav', NULL, 'ACTIVE'),
    (11, 'CV-D4-011', 'Rhea Tarin', NULL, 'ACTIVE'),
    (12, 'CV-D4-012', 'Zoya Karve', NULL, 'ACTIVE'),
    (13, 'CV-D4-013', 'Neel Vadin', NULL, 'ACTIVE'),
    (14, 'CV-D4-014', 'Anvi Daral', NULL, 'ACTIVE'),
    (15, 'CV-D4-015', 'Rehan Moran', NULL, 'ACTIVE'),
    (16, 'CV-D4-016', 'Ira Malen', NULL, 'ACTIVE'),
    (17, 'CV-D4-017', 'Nikhil Joren', NULL, 'ACTIVE'),
    (18, 'CV-D4-018', 'Siya Ravel', NULL, 'DEACTIVATED');

INSERT INTO user_accounts (account_id, account_ref, login_email, credential_verifier, consumer_id, access_state) VALUES
    (1, 'AC-D4-001', 'billing-desk1@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', NULL, 'ENABLED'),
    (2, 'AC-D4-002', 'billing-desk2@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', NULL, 'ENABLED'),
    (3, 'AC-D4-003', 'resident01@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 1, 'ENABLED'),
    (4, 'AC-D4-004', 'resident02@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 2, 'ENABLED'),
    (5, 'AC-D4-005', 'resident03@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 3, 'ENABLED'),
    (6, 'AC-D4-006', 'resident04@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 4, 'ENABLED'),
    (7, 'AC-D4-007', 'resident05@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 5, 'ENABLED'),
    (8, 'AC-D4-008', 'resident06@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 6, 'ENABLED'),
    (9, 'AC-D4-009', 'resident07@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 7, 'ENABLED'),
    (10, 'AC-D4-010', 'resident08@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 8, 'ENABLED'),
    (11, 'AC-D4-011', 'resident09@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 9, 'ENABLED'),
    (12, 'AC-D4-012', 'resident10@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 10, 'ENABLED'),
    (13, 'AC-D4-013', 'resident11@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 11, 'ENABLED'),
    (14, 'AC-D4-014', 'resident12@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 12, 'ENABLED'),
    (15, 'AC-D4-015', 'resident13@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 13, 'ENABLED'),
    (16, 'AC-D4-016', 'resident14@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 14, 'ENABLED'),
    (17, 'AC-D4-017', 'resident15@voltledger.example.invalid', X'564F4C544C45444745522D44342D4C4F47494E2D44495341424C4544', 15, 'ENABLED');

INSERT INTO enrollment_invitations (invitation_id, invitation_ref, consumer_id, issuer_account_id, intended_login_email, token_verifier, issued_at, revoked_at, redeemed_at) VALUES
    (1, 'INV-D4-001', 1, 2, 'resident01@voltledger.example.invalid', NULL, '2026-09-22 03:31:00.000000', NULL, '2026-09-22 08:31:00.000000'),
    (2, 'INV-D4-002', 2, 1, 'resident02@voltledger.example.invalid', NULL, '2026-09-22 03:32:00.000000', NULL, '2026-09-22 08:32:00.000000'),
    (3, 'INV-D4-003', 3, 2, 'resident03@voltledger.example.invalid', NULL, '2026-09-22 03:33:00.000000', NULL, '2026-09-22 08:33:00.000000'),
    (4, 'INV-D4-004', 4, 1, 'resident04@voltledger.example.invalid', NULL, '2026-09-22 03:34:00.000000', NULL, '2026-09-22 08:34:00.000000'),
    (5, 'INV-D4-005', 5, 2, 'resident05@voltledger.example.invalid', NULL, '2026-09-22 03:35:00.000000', NULL, '2026-09-22 08:35:00.000000'),
    (6, 'INV-D4-006', 6, 1, 'resident06@voltledger.example.invalid', NULL, '2026-09-22 03:36:00.000000', NULL, '2026-09-22 08:36:00.000000'),
    (7, 'INV-D4-007', 7, 2, 'resident07@voltledger.example.invalid', NULL, '2026-09-22 03:37:00.000000', NULL, '2026-09-22 08:37:00.000000'),
    (8, 'INV-D4-008', 8, 1, 'resident08@voltledger.example.invalid', NULL, '2026-09-22 03:38:00.000000', NULL, '2026-09-22 08:38:00.000000'),
    (9, 'INV-D4-009', 9, 2, 'resident09@voltledger.example.invalid', NULL, '2026-09-22 03:39:00.000000', NULL, '2026-09-22 08:39:00.000000'),
    (10, 'INV-D4-010', 10, 1, 'resident10@voltledger.example.invalid', NULL, '2026-09-22 03:40:00.000000', NULL, '2026-09-22 08:40:00.000000'),
    (11, 'INV-D4-011', 11, 2, 'resident11@voltledger.example.invalid', NULL, '2026-09-22 03:41:00.000000', NULL, '2026-09-22 08:41:00.000000'),
    (12, 'INV-D4-012', 12, 1, 'resident12@voltledger.example.invalid', NULL, '2026-09-22 03:42:00.000000', NULL, '2026-09-22 08:42:00.000000'),
    (13, 'INV-D4-013', 13, 2, 'resident13@voltledger.example.invalid', NULL, '2026-09-22 03:43:00.000000', NULL, '2026-09-22 08:43:00.000000'),
    (14, 'INV-D4-014', 14, 1, 'resident14@voltledger.example.invalid', NULL, '2026-09-22 03:44:00.000000', NULL, '2026-09-22 08:44:00.000000'),
    (15, 'INV-D4-015', 15, 2, 'resident15@voltledger.example.invalid', NULL, '2026-09-22 03:45:00.000000', NULL, '2026-09-22 08:45:00.000000'),
    (16, 'INV-D4-016', 4, 1, 'resident04@voltledger.example.invalid', NULL, '2026-09-19 03:30:00.000000', NULL, NULL),
    (17, 'INV-D4-017', 5, 2, 'resident05@voltledger.example.invalid', NULL, '2026-09-20 03:30:00.000000', '2026-09-20 08:30:00.000000', NULL),
    (18, 'INV-D4-018', 16, 1, 'resident16@voltledger.example.invalid', X'E6D563D1C65639872A67D617829120787F580801DA4E65D6820F97D3DFB9888C', '2026-12-06 03:30:00.000000', NULL, NULL);

INSERT INTO meters (meter_id, serial_number, consumer_id, predecessor_meter_id, commissioned_from, retired_on) VALUES
    (1, 'MT-D4-001', 1, NULL, '2026-10-01', NULL),
    (2, 'MT-D4-002', 2, NULL, '2026-10-01', NULL),
    (3, 'MT-D4-003', 3, NULL, '2026-10-01', NULL),
    (4, 'MT-D4-004', 4, NULL, '2026-10-01', NULL),
    (5, 'MT-D4-005', 5, NULL, '2026-10-01', NULL),
    (6, 'MT-D4-006', 6, NULL, '2026-10-01', NULL),
    (7, 'MT-D4-007', 7, NULL, '2026-10-01', NULL),
    (8, 'MT-D4-008', 8, NULL, '2026-10-01', NULL),
    (9, 'MT-D4-009', 9, NULL, '2026-10-01', NULL),
    (10, 'MT-D4-010', 10, NULL, '2026-10-01', NULL),
    (11, 'MT-D4-011', 11, NULL, '2026-10-01', NULL),
    (12, 'MT-D4-012', 12, NULL, '2026-10-01', NULL),
    (13, 'MT-D4-013', 13, NULL, '2026-10-01', NULL),
    (14, 'MT-D4-014', 14, NULL, '2026-10-01', NULL),
    (15, 'MT-D4-015', 15, NULL, '2026-10-01', NULL),
    (16, 'MT-D4-016', 1, NULL, '2026-10-01', NULL),
    (17, 'MT-D4-017', 2, NULL, '2026-10-01', NULL),
    (18, 'MT-D4-018', 3, NULL, '2026-10-01', NULL);

INSERT INTO meter_readings (reading_id, meter_id, slot_month, reading_kind, cumulative_kwh, recorded_at) VALUES
    (1, 1, '2026-10-01', 'BASELINE', 1137.125, '2026-10-01 03:31:00.000000'),
    (2, 1, '2026-10-01', 'CLOSING', 1487.125, '2026-10-31 12:31:00.000000'),
    (3, 1, '2026-11-01', 'CLOSING', 1667.125, '2026-11-30 12:31:00.000000'),
    (4, 2, '2026-10-01', 'BASELINE', 1274.125, '2026-10-01 03:32:00.000000'),
    (5, 2, '2026-10-01', 'CLOSING', 1274.125, '2026-10-31 12:32:00.000000'),
    (6, 2, '2026-11-01', 'CLOSING', 1274.125, '2026-11-30 12:32:00.000000'),
    (7, 3, '2026-10-01', 'BASELINE', 1411.125, '2026-10-01 03:33:00.000000'),
    (8, 3, '2026-10-01', 'CLOSING', 1511.125, '2026-10-31 12:33:00.000000'),
    (9, 3, '2026-11-01', 'CLOSING', 1601.125, '2026-11-30 12:33:00.000000'),
    (10, 4, '2026-10-01', 'BASELINE', 1548.125, '2026-10-01 03:34:00.000000'),
    (11, 4, '2026-10-01', 'CLOSING', 1748.125, '2026-10-31 12:34:00.000000'),
    (12, 4, '2026-11-01', 'CLOSING', 1848.125, '2026-11-30 12:34:00.000000'),
    (13, 5, '2026-10-01', 'BASELINE', 1685.125, '2026-10-01 03:35:00.000000'),
    (14, 5, '2026-10-01', 'CLOSING', 1985.125, '2026-10-31 12:35:00.000000'),
    (15, 5, '2026-11-01', 'CLOSING', 2185.125, '2026-11-30 12:35:00.000000'),
    (16, 6, '2026-10-01', 'BASELINE', 1822.125, '2026-10-01 03:36:00.000000'),
    (17, 6, '2026-10-01', 'CLOSING', 2123.125, '2026-10-31 12:36:00.000000'),
    (18, 6, '2026-11-01', 'CLOSING', 2423.125, '2026-11-30 12:36:00.000000'),
    (19, 7, '2026-10-01', 'BASELINE', 1959.125, '2026-10-01 03:37:00.000000'),
    (20, 7, '2026-10-01', 'CLOSING', 2026.550, '2026-10-31 12:37:00.000000'),
    (21, 7, '2026-11-01', 'CLOSING', 2329.050, '2026-11-30 12:37:00.000000'),
    (22, 8, '2026-10-01', 'BASELINE', 2096.125, '2026-10-01 03:38:00.000000'),
    (23, 8, '2026-10-01', 'CLOSING', 2778.875, '2026-10-31 12:38:00.000000'),
    (24, 8, '2026-11-01', 'CLOSING', 3917.620, '2026-11-30 12:38:00.000000'),
    (25, 9, '2026-10-01', 'BASELINE', 2233.125, '2026-10-01 03:39:00.000000'),
    (26, 9, '2026-10-01', 'CLOSING', 2333.135, '2026-10-31 12:39:00.000000'),
    (27, 9, '2026-11-01', 'CLOSING', 2453.135, '2026-11-30 12:39:00.000000'),
    (28, 10, '2026-10-01', 'BASELINE', 2370.125, '2026-10-01 03:40:00.000000'),
    (29, 10, '2026-10-01', 'CLOSING', 2515.125, '2026-10-31 12:40:00.000000'),
    (30, 10, '2026-11-01', 'CLOSING', 2515.130, '2026-11-30 12:40:00.000000'),
    (31, 11, '2026-10-01', 'BASELINE', 2507.125, '2026-10-01 03:41:00.000000'),
    (32, 11, '2026-10-01', 'CLOSING', 2727.575, '2026-11-01 12:41:00.000000'),
    (33, 11, '2026-11-01', 'CLOSING', 2977.700, '2026-11-30 12:41:00.000000'),
    (34, 12, '2026-10-01', 'BASELINE', 2644.125, '2026-10-01 03:42:00.000000'),
    (35, 12, '2026-10-01', 'CLOSING', 2739.125, '2026-10-31 12:42:00.000000'),
    (36, 12, '2026-11-01', 'CLOSING', 3104.750, '2026-11-30 12:42:00.000000'),
    (37, 13, '2026-10-01', 'BASELINE', 2781.125, '2026-10-01 03:43:00.000000'),
    (38, 13, '2026-10-01', 'CLOSING', 3141.650, '2026-10-31 12:43:00.000000'),
    (39, 13, '2026-11-01', 'CLOSING', 3596.900, '2026-11-30 12:43:00.000000'),
    (40, 14, '2026-10-01', 'BASELINE', 2918.125, '2026-10-01 03:44:00.000000'),
    (41, 14, '2026-10-01', 'CLOSING', 2966.125, '2026-10-31 12:44:00.000000'),
    (42, 14, '2026-11-01', 'CLOSING', 3266.125, '2026-11-30 12:44:00.000000'),
    (43, 15, '2026-10-01', 'BASELINE', 3055.125, '2026-10-01 03:45:00.000000'),
    (44, 15, '2026-10-01', 'CLOSING', 3330.125, '2026-10-31 12:45:00.000000'),
    (45, 15, '2026-11-01', 'CLOSING', 3425.125, '2026-11-30 12:45:00.000000'),
    (46, 16, '2026-10-01', 'BASELINE', 3192.125, '2026-10-01 03:46:00.000000'),
    (47, 16, '2026-10-01', 'CLOSING', 3287.125, '2026-10-31 12:46:00.000000'),
    (48, 16, '2026-11-01', 'CLOSING', 3447.125, '2026-11-30 12:46:00.000000'),
    (49, 17, '2026-10-01', 'BASELINE', 3329.125, '2026-10-01 03:47:00.000000'),
    (50, 17, '2026-10-01', 'CLOSING', 3559.125, '2026-10-31 12:47:00.000000'),
    (51, 17, '2026-11-01', 'CLOSING', 3859.125, '2026-11-30 12:47:00.000000'),
    (52, 18, '2026-10-01', 'BASELINE', 3466.125, '2026-10-01 03:48:00.000000'),
    (53, 18, '2026-10-01', 'CLOSING', 3466.130, '2026-10-31 12:48:00.000000'),
    (54, 18, '2026-11-01', 'CLOSING', 3611.130, '2026-11-30 12:48:00.000000');

INSERT INTO tariff_versions (tariff_version_id, version_ref, version_name, effective_month, configured_fixed_inr, published_at) VALUES
    (1, 'TV-D4-OCT', 'Academic demo tariff October', '2026-10-01', 100.00, '2026-09-24 05:30:00.000000'),
    (2, 'TV-D4-NOV', 'Academic demo tariff November', '2026-11-01', 110.00, '2026-10-24 05:30:00.000000');

INSERT INTO tariff_slabs (slab_id, tariff_version_id, slab_no, lower_kwh, upper_kwh, rate_inr_per_kwh) VALUES
    (1, 1, 1, 0, 100, 3.0000),
    (2, 1, 2, 100, 200, 4.5000),
    (3, 1, 3, 200, 300, 6.0000),
    (4, 1, 4, 300, NULL, 7.5000),
    (5, 2, 1, 0, 100, 3.2000),
    (6, 2, 2, 100, 200, 4.8000),
    (7, 2, 3, 200, 300, 6.2000),
    (8, 2, 4, 300, NULL, 7.8000);

INSERT INTO bills (bill_id, bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id, tariff_version_id, due_date, posted_total_inr) VALUES
    (1, 'B-D4-001', 1, '2026-10-01', 1, 2, 1, '2026-11-17', 1825.00),
    (2, 'B-D4-002', 2, '2026-10-01', 4, 5, 1, '2026-11-17', 100.00),
    (3, 'B-D4-003', 3, '2026-10-01', 7, 8, 1, '2026-11-17', 400.00),
    (4, 'B-D4-004', 4, '2026-10-01', 10, 11, 1, '2026-11-17', 850.00),
    (5, 'B-D4-005', 5, '2026-10-01', 13, 14, 1, '2026-11-17', 1450.00),
    (6, 'B-D4-006', 6, '2026-10-01', 16, 17, 1, '2026-11-17', 1457.50),
    (7, 'B-D4-007', 7, '2026-10-01', 19, 20, 1, '2026-11-17', 302.28),
    (8, 'B-D4-008', 8, '2026-10-01', 22, 23, 1, '2026-11-17', 4320.63),
    (9, 'B-D4-009', 9, '2026-10-01', 25, 26, 1, '2026-11-17', 400.05),
    (10, 'B-D4-010', 10, '2026-10-01', 28, 29, 1, '2026-11-17', 602.50),
    (11, 'B-D4-011', 11, '2026-10-01', 31, 32, 1, '2026-11-17', 972.70),
    (12, 'B-D4-012', 12, '2026-10-01', 34, 35, 1, '2026-11-17', 385.00),
    (13, 'B-D4-013', 13, '2026-10-01', 37, 38, 1, '2026-11-17', 1903.94),
    (14, 'B-D4-014', 14, '2026-10-01', 40, 41, 1, '2026-11-17', 244.00),
    (15, 'B-D4-015', 15, '2026-10-01', 43, 44, 1, '2026-11-17', 1300.00),
    (16, 'B-D4-016', 16, '2026-10-01', 46, 47, 1, '2026-11-17', 385.00),
    (17, 'B-D4-017', 17, '2026-10-01', 49, 50, 1, '2026-11-17', 1030.00),
    (18, 'B-D4-018', 18, '2026-10-01', 52, 53, 1, '2026-11-17', 100.02),
    (19, 'B-D4-019', 1, '2026-11-01', 2, 3, 2, '2026-12-17', 814.00),
    (20, 'B-D4-020', 2, '2026-11-01', 5, 6, 2, '2026-12-17', 110.00),
    (21, 'B-D4-021', 3, '2026-11-01', 8, 9, 2, '2026-12-17', 398.00),
    (22, 'B-D4-022', 4, '2026-11-01', 11, 12, 2, '2026-12-17', 430.00),
    (23, 'B-D4-023', 5, '2026-11-01', 14, 15, 2, '2026-12-17', 910.00),
    (24, 'B-D4-024', 6, '2026-11-01', 17, 18, 2, '2026-12-17', 1530.00),
    (25, 'B-D4-025', 7, '2026-11-01', 20, 21, 2, '2026-12-17', 1549.50),
    (26, 'B-D4-026', 8, '2026-11-01', 23, 24, 2, '2026-12-17', 8072.21),
    (27, 'B-D4-027', 9, '2026-11-01', 26, 27, 2, '2026-12-17', 526.00),
    (28, 'B-D4-028', 10, '2026-11-01', 29, 30, 2, '2026-12-17', 110.02),
    (29, 'B-D4-029', 11, '2026-11-01', 32, 33, 2, '2026-12-17', 1220.78),
    (30, 'B-D4-030', 12, '2026-11-01', 35, 36, 2, '2026-12-17', 2041.88),
    (31, 'B-D4-031', 13, '2026-11-01', 38, 39, 2, '2026-12-17', 2740.95),
    (32, 'B-D4-032', 14, '2026-11-01', 41, 42, 2, '2026-12-17', 1530.00),
    (33, 'B-D4-033', 15, '2026-11-01', 44, 45, 2, '2026-12-17', 414.00),
    (34, 'B-D4-034', 16, '2026-11-01', 47, 48, 2, '2026-12-17', 718.00),
    (35, 'B-D4-035', 17, '2026-11-01', 50, 51, 2, '2026-12-17', 1530.00),
    (36, 'B-D4-036', 18, '2026-11-01', 53, 54, 2, '2026-12-17', 646.00);

INSERT INTO bill_items (bill_id, line_no, slab_id, posted_line_inr) VALUES
    (1, 1, NULL, 100.00),
    (1, 2, 1, 300.00),
    (1, 3, 2, 450.00),
    (1, 4, 3, 600.00),
    (1, 5, 4, 375.00),
    (2, 1, NULL, 100.00),
    (3, 1, NULL, 100.00),
    (3, 2, 1, 300.00),
    (4, 1, NULL, 100.00),
    (4, 2, 1, 300.00),
    (4, 3, 2, 450.00),
    (5, 1, NULL, 100.00),
    (5, 2, 1, 300.00),
    (5, 3, 2, 450.00),
    (5, 4, 3, 600.00),
    (6, 1, NULL, 100.00),
    (6, 2, 1, 300.00),
    (6, 3, 2, 450.00),
    (6, 4, 3, 600.00),
    (6, 5, 4, 7.50),
    (7, 1, NULL, 100.00),
    (7, 2, 1, 202.28),
    (8, 1, NULL, 100.00),
    (8, 2, 1, 300.00),
    (8, 3, 2, 450.00),
    (8, 4, 3, 600.00),
    (8, 5, 4, 2870.63),
    (9, 1, NULL, 100.00),
    (9, 2, 1, 300.00),
    (9, 3, 2, 0.05),
    (10, 1, NULL, 100.00),
    (10, 2, 1, 300.00),
    (10, 3, 2, 202.50),
    (11, 1, NULL, 100.00),
    (11, 2, 1, 300.00),
    (11, 3, 2, 450.00),
    (11, 4, 3, 122.70),
    (12, 1, NULL, 100.00),
    (12, 2, 1, 285.00),
    (13, 1, NULL, 100.00),
    (13, 2, 1, 300.00),
    (13, 3, 2, 450.00),
    (13, 4, 3, 600.00),
    (13, 5, 4, 453.94),
    (14, 1, NULL, 100.00),
    (14, 2, 1, 144.00),
    (15, 1, NULL, 100.00),
    (15, 2, 1, 300.00),
    (15, 3, 2, 450.00),
    (15, 4, 3, 450.00),
    (16, 1, NULL, 100.00),
    (16, 2, 1, 285.00),
    (17, 1, NULL, 100.00),
    (17, 2, 1, 300.00),
    (17, 3, 2, 450.00),
    (17, 4, 3, 180.00),
    (18, 1, NULL, 100.00),
    (18, 2, 1, 0.02),
    (19, 1, NULL, 110.00),
    (19, 2, 5, 320.00),
    (19, 3, 6, 384.00),
    (20, 1, NULL, 110.00),
    (21, 1, NULL, 110.00),
    (21, 2, 5, 288.00),
    (22, 1, NULL, 110.00),
    (22, 2, 5, 320.00),
    (23, 1, NULL, 110.00),
    (23, 2, 5, 320.00),
    (23, 3, 6, 480.00),
    (24, 1, NULL, 110.00),
    (24, 2, 5, 320.00),
    (24, 3, 6, 480.00),
    (24, 4, 7, 620.00),
    (25, 1, NULL, 110.00),
    (25, 2, 5, 320.00),
    (25, 3, 6, 480.00),
    (25, 4, 7, 620.00),
    (25, 5, 8, 19.50),
    (26, 1, NULL, 110.00),
    (26, 2, 5, 320.00),
    (26, 3, 6, 480.00),
    (26, 4, 7, 620.00),
    (26, 5, 8, 6542.21),
    (27, 1, NULL, 110.00),
    (27, 2, 5, 320.00),
    (27, 3, 6, 96.00),
    (28, 1, NULL, 110.00),
    (28, 2, 5, 0.02),
    (29, 1, NULL, 110.00),
    (29, 2, 5, 320.00),
    (29, 3, 6, 480.00),
    (29, 4, 7, 310.78),
    (30, 1, NULL, 110.00),
    (30, 2, 5, 320.00),
    (30, 3, 6, 480.00),
    (30, 4, 7, 620.00),
    (30, 5, 8, 511.88),
    (31, 1, NULL, 110.00),
    (31, 2, 5, 320.00),
    (31, 3, 6, 480.00),
    (31, 4, 7, 620.00),
    (31, 5, 8, 1210.95),
    (32, 1, NULL, 110.00),
    (32, 2, 5, 320.00),
    (32, 3, 6, 480.00),
    (32, 4, 7, 620.00),
    (33, 1, NULL, 110.00),
    (33, 2, 5, 304.00),
    (34, 1, NULL, 110.00),
    (34, 2, 5, 320.00),
    (34, 3, 6, 288.00),
    (35, 1, NULL, 110.00),
    (35, 2, 5, 320.00),
    (35, 3, 6, 480.00),
    (35, 4, 7, 620.00),
    (36, 1, NULL, 110.00),
    (36, 2, 5, 320.00),
    (36, 3, 6, 216.00);

INSERT INTO payments (payment_id, payment_ref, receipt_ref, bill_id, initiator_account_id, request_token, posted_inr, posted_at) VALUES
    (1, 'PAY-D4-001', 'RCPT-D4-001', 9, 11, X'64342D617474656D70742D303031', 400.05, '2026-11-02 09:39:00.000000'),
    (2, 'PAY-D4-002', 'RCPT-D4-002', 4, 6, X'64342D617474656D70742D303031', 283.33, '2026-11-05 09:34:00.000000'),
    (3, 'PAY-D4-003', 'RCPT-D4-003', 7, 1, X'64342D617474656D70742D303031', 100.76, '2026-11-08 09:37:00.000000'),
    (4, 'PAY-D4-004', 'RCPT-D4-004', 2, 4, X'64342D617474656D70742D303031', 100.00, '2026-11-09 09:32:00.000000'),
    (5, 'PAY-D4-005', 'RCPT-D4-005', 5, 7, X'64342D617474656D70742D303031', 483.33, '2026-11-09 09:35:00.000000'),
    (6, 'PAY-D4-006', 'RCPT-D4-006', 1, 3, X'64342D617474656D70742D303031', 1825.00, '2026-11-10 09:31:00.000000'),
    (7, 'PAY-D4-007', 'RCPT-D4-007', 16, 3, X'64342D617474656D70742D303032', 128.33, '2026-11-10 09:46:00.000000'),
    (8, 'PAY-D4-008', 'RCPT-D4-008', 8, 10, X'64342D617474656D70742D303031', 1440.21, '2026-11-11 09:38:00.000000'),
    (9, 'PAY-D4-009', 'RCPT-D4-009', 15, 17, X'64342D617474656D70742D303031', 1300.00, '2026-11-12 09:45:00.000000'),
    (10, 'PAY-D4-010', 'RCPT-D4-010', 7, 9, X'64342D617474656D70742D303031', 201.52, '2026-11-14 09:37:00.000000'),
    (11, 'PAY-D4-011', 'RCPT-D4-011', 10, 12, X'64342D617474656D70742D303031', 200.83, '2026-11-16 09:40:00.000000'),
    (12, 'PAY-D4-012', 'RCPT-D4-012', 12, 14, X'64342D617474656D70742D303031', 385.00, '2026-11-17 09:42:00.000000'),
    (13, 'PAY-D4-013', 'RCPT-D4-013', 3, 5, X'64342D617474656D70742D303031', 400.00, '2026-11-18 09:33:00.000000'),
    (14, 'PAY-D4-014', 'RCPT-D4-014', 4, 6, X'64342D617474656D70742D303032', 566.67, '2026-11-20 09:34:00.000000'),
    (15, 'PAY-D4-015', 'RCPT-D4-015', 6, 8, X'64342D617474656D70742D303031', 364.37, '2026-11-20 09:36:00.000000'),
    (16, 'PAY-D4-016', 'RCPT-D4-016', 13, 15, X'64342D617474656D70742D303031', 475.98, '2026-11-24 09:43:00.000000'),
    (17, 'PAY-D4-017', 'RCPT-D4-017', 8, 10, X'64342D617474656D70742D303032', 1080.15, '2026-11-25 09:38:00.000000'),
    (18, 'PAY-D4-018', 'RCPT-D4-018', 17, 4, X'64342D617474656D70742D303032', 1030.00, '2026-11-30 09:47:00.000000'),
    (19, 'PAY-D4-019', 'RCPT-D4-019', 21, 5, X'64342D617474656D70742D303032', 398.00, '2026-12-03 09:33:00.000000'),
    (20, 'PAY-D4-020', 'RCPT-D4-020', 24, 8, X'64342D617474656D70742D303032', 382.50, '2026-12-03 09:36:00.000000'),
    (21, 'PAY-D4-021', 'RCPT-D4-021', 27, 11, X'64342D617474656D70742D303032', 526.00, '2026-12-03 09:39:00.000000'),
    (22, 'PAY-D4-022', 'RCPT-D4-022', 35, 1, X'64342D617474656D70742D303032', 382.50, '2026-12-03 09:47:00.000000'),
    (23, 'PAY-D4-023', 'RCPT-D4-023', 19, 1, X'64342D617474656D70742D303033', 814.00, '2026-12-04 09:31:00.000000'),
    (24, 'PAY-D4-024', 'RCPT-D4-024', 23, 7, X'64342D617474656D70742D303032', 303.33, '2026-12-04 09:35:00.000000'),
    (25, 'PAY-D4-025', 'RCPT-D4-025', 26, 10, X'64342D617474656D70742D303033', 2018.05, '2026-12-04 09:38:00.000000'),
    (26, 'PAY-D4-026', 'RCPT-D4-026', 32, 16, X'64342D617474656D70742D303031', 510.00, '2026-12-04 09:44:00.000000'),
    (27, 'PAY-D4-027', 'RCPT-D4-027', 20, 4, X'64342D617474656D70742D303033', 36.66, '2026-12-05 09:32:00.000000'),
    (28, 'PAY-D4-028', 'RCPT-D4-028', 23, 1, X'64342D617474656D70742D303034', 606.67, '2026-12-05 09:35:00.000000'),
    (29, 'PAY-D4-029', 'RCPT-D4-029', 25, 9, X'64342D617474656D70742D303032', 1549.50, '2026-12-05 09:37:00.000000'),
    (30, 'PAY-D4-030', 'RCPT-D4-030', 29, 13, X'64342D617474656D70742D303031', 406.92, '2026-12-05 09:41:00.000000'),
    (31, 'PAY-D4-031', 'RCPT-D4-031', 30, 14, X'64342D617474656D70742D303032', 2041.88, '2026-12-05 09:42:00.000000'),
    (32, 'PAY-D4-032', 'RCPT-D4-032', 36, 5, X'64342D617474656D70742D303033', 646.00, '2026-12-05 09:48:00.000000');

INSERT INTO complaints (complaint_id, complaint_ref, general_consumer_id, context_bill_id, context_meter_id, subject, description) VALUES
    (1, 'CMP-D4-001', NULL, 1, NULL, 'October bill higher than expected', 'The appliance load increased this month. Please explain the top rate band. Service area: Jayanagar.'),
    (2, 'CMP-D4-002', NULL, NULL, 2, 'Meter display blank during inspection', 'The utility cabinet display went blank during a scheduled inspection. Service area: JP Nagar.'),
    (3, 'CMP-D4-003', 3, NULL, NULL, 'Reading appointment enquiry', 'Please confirm how to arrange access to the shared meter cabinet. Service area: Yelahanka.'),
    (4, 'CMP-D4-004', NULL, 4, NULL, 'Two-band charge clarification', 'Please confirm the allocation at the 200 kWh boundary. Service area: Malleshwaram.'),
    (5, 'CMP-D4-005', NULL, NULL, 5, 'Meter display intermittently freezes', 'The display stopped cycling while the cabinet was open for access. Service area: Basavanagudi.'),
    (6, 'CMP-D4-006', 6, NULL, NULL, 'Simulated receipt availability', 'Please explain where a receipt for the recent partial payment will appear. Service area: Banashankari.'),
    (7, 'CMP-D4-007', NULL, 7, NULL, 'Receipts for two installments', 'Both installments are successful. Please confirm that they settle the same bill. Service area: Rajajinagar.'),
    (8, 'CMP-D4-008', NULL, NULL, 8, 'Suspected cumulative reading discrepancy', 'The closing value looks high after extended equipment use. Service area: Hebbal.'),
    (9, 'CMP-D4-009', 9, NULL, NULL, 'Tariff change information', 'Please clarify which tariff applies after the November start date. Service area: Vijayanagar.'),
    (10, 'CMP-D4-010', NULL, 28, NULL, 'Fixed charge on fractional usage', 'The balance looks close to the standing charge. Please confirm the measured use. Service area: Indiranagar.'),
    (11, 'CMP-D4-011', NULL, NULL, 11, 'October reading posted a day later', 'The meter was observed at month-end but appeared in the record in November. Service area: Kadugodi.'),
    (12, 'CMP-D4-012', 12, NULL, NULL, 'General utility cabinet access', 'Please coordinate the next access window with the building caretaker. Service area: Hennur.'),
    (13, 'CMP-D4-013', NULL, 31, NULL, 'High November bill review', 'Please check the high usage and confirm that November rates were applied. Service area: Kengeri.'),
    (14, 'CMP-D4-014', NULL, NULL, 14, 'Register flicker after power restoration', 'The meter flashed briefly after supply resumed at the premises. Service area: Kalyan Nagar.'),
    (15, 'CMP-D4-015', 15, NULL, NULL, 'Closed-month billing schedule', 'Please explain why a bill is issued after the month has ended. Service area: Banaswadi.'),
    (16, 'CMP-D4-016', NULL, 16, NULL, 'Second meter bill clarification', 'Please distinguish this second meter bill from the first meter bill for the same profile. Service area: Jayanagar.'),
    (17, 'CMP-D4-017', NULL, NULL, 17, 'Check serial label on second meter', 'The cabinet contains two labels. Please confirm which serial tracks this supply. Service area: JP Nagar.'),
    (18, 'CMP-D4-018', 17, NULL, NULL, 'New service enquiry before enrollment', 'The prospective consumer asked the service desk about the electricity enrollment process. Service area: Jayanagar.');

INSERT INTO complaint_events (complaint_id, event_seq, actor_account_id, new_status, event_at, event_note, note_visibility) VALUES
    (1, 1, 3, 'OPEN', '2026-11-08 03:30:00.000000', NULL, NULL),
    (1, 2, 2, 'IN_PROGRESS', '2026-11-08 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (1, 3, 2, 'RESOLVED', '2026-11-08 09:30:00.000000', 'Confirmed 350 kWh and itemized the fixed fee and four energy bands.', 'CONSUMER'),
    (1, 4, 3, 'IN_PROGRESS', '2026-11-08 12:30:00.000000', 'Please explain how the final 50 kWh was identified from the closing reading.', 'CONSUMER'),
    (2, 1, 4, 'OPEN', '2026-11-09 03:30:00.000000', NULL, NULL),
    (2, 2, 2, 'IN_PROGRESS', '2026-11-09 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (3, 1, 5, 'OPEN', '2026-11-10 03:30:00.000000', NULL, NULL),
    (4, 1, 6, 'OPEN', '2026-11-11 03:30:00.000000', NULL, NULL),
    (4, 2, 2, 'IN_PROGRESS', '2026-11-11 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (4, 3, 2, 'RESOLVED', '2026-11-11 09:30:00.000000', 'Confirmed that usage exactly at 200 kWh fills only the first two bands.', 'CONSUMER'),
    (5, 1, 7, 'OPEN', '2026-11-12 03:30:00.000000', NULL, NULL),
    (5, 2, 2, 'IN_PROGRESS', '2026-11-12 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (5, 3, 2, 'RESOLVED', '2026-11-12 09:30:00.000000', 'A site check confirmed the display recovered and the recorded reading stayed intact.', 'CONSUMER'),
    (5, 4, 2, 'CLOSED', '2026-11-12 12:30:00.000000', NULL, NULL),
    (6, 1, 8, 'OPEN', '2026-11-22 03:30:00.000000', NULL, NULL),
    (6, 2, 2, 'IN_PROGRESS', '2026-11-22 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (6, 3, 2, 'RESOLVED', '2026-11-22 09:30:00.000000', 'Confirmed that the posted payment has its own receipt and remaining balance.', 'CONSUMER'),
    (7, 1, 9, 'OPEN', '2026-11-15 03:30:00.000000', NULL, NULL),
    (7, 2, 2, 'IN_PROGRESS', '2026-11-15 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (7, 3, 2, 'RESOLVED', '2026-11-15 09:30:00.000000', 'Both receipts correspond to distinct postings on this bill and the balance is zero.', 'CONSUMER'),
    (7, 4, 2, 'CLOSED', '2026-11-15 12:30:00.000000', NULL, NULL),
    (8, 1, 10, 'OPEN', '2026-11-17 03:30:00.000000', NULL, NULL),
    (8, 2, 2, 'IN_PROGRESS', '2026-11-17 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (8, 3, 2, 'RESOLVED', '2026-11-17 09:30:00.000000', 'The cumulative register was checked against the recorded month-end display.', 'CONSUMER'),
    (8, 4, 2, 'IN_PROGRESS', '2026-11-17 12:30:00.000000', 'Please recheck the same register after the cabinet lighting was restored.', 'CONSUMER'),
    (8, 5, 2, 'RESOLVED', '2026-11-17 15:30:00.000000', 'The cumulative register was checked against the recorded month-end display.', 'CONSUMER'),
    (9, 1, 11, 'OPEN', '2026-11-19 03:30:00.000000', NULL, NULL),
    (9, 2, 2, 'IN_PROGRESS', '2026-11-19 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (10, 1, 12, 'OPEN', '2026-12-03 03:30:00.000000', NULL, NULL),
    (11, 1, 13, 'OPEN', '2026-11-24 03:30:00.000000', NULL, NULL),
    (11, 2, 2, 'IN_PROGRESS', '2026-11-24 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (11, 3, 2, 'RESOLVED', '2026-11-24 09:30:00.000000', 'Confirmed October capture and documented the delayed acceptance separately.', 'CONSUMER'),
    (12, 1, 14, 'OPEN', '2026-11-25 03:30:00.000000', NULL, NULL),
    (12, 2, 2, 'IN_PROGRESS', '2026-11-25 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (13, 1, 15, 'OPEN', '2026-12-04 03:30:00.000000', NULL, NULL),
    (13, 2, 2, 'IN_PROGRESS', '2026-12-04 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (14, 1, 16, 'OPEN', '2026-11-27 03:30:00.000000', NULL, NULL),
    (14, 2, 2, 'IN_PROGRESS', '2026-11-27 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (14, 3, 2, 'RESOLVED', '2026-11-27 09:30:00.000000', 'The register resumed normal operation and no recorded value needed correction.', 'CONSUMER'),
    (14, 4, 2, 'CLOSED', '2026-11-27 12:30:00.000000', NULL, NULL),
    (15, 1, 17, 'OPEN', '2026-11-28 03:30:00.000000', NULL, NULL),
    (15, 2, 2, 'IN_PROGRESS', '2026-11-28 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (15, 3, 2, 'RESOLVED', '2026-11-28 09:30:00.000000', 'Explained the completed-month calculation and 15-calendar-day due period.', 'CONSUMER'),
    (16, 1, 3, 'OPEN', '2026-11-29 03:30:00.000000', NULL, NULL),
    (17, 1, 4, 'OPEN', '2026-12-04 03:30:00.000000', NULL, NULL),
    (17, 2, 2, 'IN_PROGRESS', '2026-12-04 06:30:00.000000', 'Assigned to the academic utility service desk for review.', 'INTERNAL'),
    (17, 3, 2, 'RESOLVED', '2026-12-04 09:30:00.000000', 'Confirmed the serial against the retained meter record and its November observation.', 'CONSUMER'),
    (17, 4, 2, 'CLOSED', '2026-12-04 12:30:00.000000', NULL, NULL),
    (18, 1, 2, 'OPEN', '2026-12-05 03:30:00.000000', NULL, NULL);

INSERT INTO audit_events (audit_id, audit_ref, actor_account_id, action_code, occurred_at, target_kind, target_ref, reason, safe_change_summary) VALUES
    (1, 'AUD-D4-001', 1, 'ISSUE_INVITATION', '2026-09-19 03:30:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-016', NULL, 'Invitation issued for CV-D4-004.'),
    (2, 'AUD-D4-002', 2, 'ISSUE_INVITATION', '2026-09-20 03:30:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-017', NULL, 'Invitation issued for CV-D4-005.'),
    (3, 'AUD-D4-003', 2, 'REVOKE_INVITATION', '2026-09-20 08:30:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-017', 'Service desk cancelled the first grant.', 'Unused invitation revoked before reissue.'),
    (4, 'AUD-D4-004', 2, 'ISSUE_INVITATION', '2026-09-22 03:31:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-001', NULL, 'Invitation issued for CV-D4-001.'),
    (5, 'AUD-D4-005', 1, 'ISSUE_INVITATION', '2026-09-22 03:32:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-002', NULL, 'Invitation issued for CV-D4-002.'),
    (6, 'AUD-D4-006', 2, 'ISSUE_INVITATION', '2026-09-22 03:33:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-003', NULL, 'Invitation issued for CV-D4-003.'),
    (7, 'AUD-D4-007', 1, 'ISSUE_INVITATION', '2026-09-22 03:34:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-004', NULL, 'Invitation issued for CV-D4-004.'),
    (8, 'AUD-D4-008', 2, 'ISSUE_INVITATION', '2026-09-22 03:35:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-005', NULL, 'Invitation issued for CV-D4-005.'),
    (9, 'AUD-D4-009', 1, 'ISSUE_INVITATION', '2026-09-22 03:36:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-006', NULL, 'Invitation issued for CV-D4-006.'),
    (10, 'AUD-D4-010', 2, 'ISSUE_INVITATION', '2026-09-22 03:37:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-007', NULL, 'Invitation issued for CV-D4-007.'),
    (11, 'AUD-D4-011', 1, 'ISSUE_INVITATION', '2026-09-22 03:38:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-008', NULL, 'Invitation issued for CV-D4-008.'),
    (12, 'AUD-D4-012', 2, 'ISSUE_INVITATION', '2026-09-22 03:39:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-009', NULL, 'Invitation issued for CV-D4-009.'),
    (13, 'AUD-D4-013', 1, 'ISSUE_INVITATION', '2026-09-22 03:40:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-010', NULL, 'Invitation issued for CV-D4-010.'),
    (14, 'AUD-D4-014', 2, 'ISSUE_INVITATION', '2026-09-22 03:41:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-011', NULL, 'Invitation issued for CV-D4-011.'),
    (15, 'AUD-D4-015', 1, 'ISSUE_INVITATION', '2026-09-22 03:42:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-012', NULL, 'Invitation issued for CV-D4-012.'),
    (16, 'AUD-D4-016', 2, 'ISSUE_INVITATION', '2026-09-22 03:43:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-013', NULL, 'Invitation issued for CV-D4-013.'),
    (17, 'AUD-D4-017', 1, 'ISSUE_INVITATION', '2026-09-22 03:44:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-014', NULL, 'Invitation issued for CV-D4-014.'),
    (18, 'AUD-D4-018', 2, 'ISSUE_INVITATION', '2026-09-22 03:45:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-015', NULL, 'Invitation issued for CV-D4-015.'),
    (19, 'AUD-D4-019', 3, 'REDEEM_INVITATION', '2026-09-22 08:31:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-001', NULL, 'Enrollment created AC-D4-003 for CV-D4-001.'),
    (20, 'AUD-D4-020', 4, 'REDEEM_INVITATION', '2026-09-22 08:32:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-002', NULL, 'Enrollment created AC-D4-004 for CV-D4-002.'),
    (21, 'AUD-D4-021', 5, 'REDEEM_INVITATION', '2026-09-22 08:33:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-003', NULL, 'Enrollment created AC-D4-005 for CV-D4-003.'),
    (22, 'AUD-D4-022', 6, 'REDEEM_INVITATION', '2026-09-22 08:34:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-004', NULL, 'Enrollment created AC-D4-006 for CV-D4-004.'),
    (23, 'AUD-D4-023', 7, 'REDEEM_INVITATION', '2026-09-22 08:35:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-005', NULL, 'Enrollment created AC-D4-007 for CV-D4-005.'),
    (24, 'AUD-D4-024', 8, 'REDEEM_INVITATION', '2026-09-22 08:36:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-006', NULL, 'Enrollment created AC-D4-008 for CV-D4-006.'),
    (25, 'AUD-D4-025', 9, 'REDEEM_INVITATION', '2026-09-22 08:37:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-007', NULL, 'Enrollment created AC-D4-009 for CV-D4-007.'),
    (26, 'AUD-D4-026', 10, 'REDEEM_INVITATION', '2026-09-22 08:38:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-008', NULL, 'Enrollment created AC-D4-010 for CV-D4-008.'),
    (27, 'AUD-D4-027', 11, 'REDEEM_INVITATION', '2026-09-22 08:39:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-009', NULL, 'Enrollment created AC-D4-011 for CV-D4-009.'),
    (28, 'AUD-D4-028', 12, 'REDEEM_INVITATION', '2026-09-22 08:40:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-010', NULL, 'Enrollment created AC-D4-012 for CV-D4-010.'),
    (29, 'AUD-D4-029', 13, 'REDEEM_INVITATION', '2026-09-22 08:41:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-011', NULL, 'Enrollment created AC-D4-013 for CV-D4-011.'),
    (30, 'AUD-D4-030', 14, 'REDEEM_INVITATION', '2026-09-22 08:42:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-012', NULL, 'Enrollment created AC-D4-014 for CV-D4-012.'),
    (31, 'AUD-D4-031', 15, 'REDEEM_INVITATION', '2026-09-22 08:43:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-013', NULL, 'Enrollment created AC-D4-015 for CV-D4-013.'),
    (32, 'AUD-D4-032', 16, 'REDEEM_INVITATION', '2026-09-22 08:44:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-014', NULL, 'Enrollment created AC-D4-016 for CV-D4-014.'),
    (33, 'AUD-D4-033', 17, 'REDEEM_INVITATION', '2026-09-22 08:45:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-015', NULL, 'Enrollment created AC-D4-017 for CV-D4-015.'),
    (34, 'AUD-D4-034', 1, 'PUBLISH_TARIFF', '2026-09-24 05:30:00.000000', 'TARIFF_VERSION', 'TV-D4-OCT', NULL, 'Four academic rate bands effective 2026-10-01.'),
    (35, 'AUD-D4-035', 1, 'COMMISSION_METER', '2026-10-01 03:31:00.000000', 'METER', 'MT-D4-001', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (36, 'AUD-D4-036', 1, 'COMMISSION_METER', '2026-10-01 03:32:00.000000', 'METER', 'MT-D4-002', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (37, 'AUD-D4-037', 1, 'COMMISSION_METER', '2026-10-01 03:33:00.000000', 'METER', 'MT-D4-003', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (38, 'AUD-D4-038', 1, 'COMMISSION_METER', '2026-10-01 03:34:00.000000', 'METER', 'MT-D4-004', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (39, 'AUD-D4-039', 1, 'COMMISSION_METER', '2026-10-01 03:35:00.000000', 'METER', 'MT-D4-005', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (40, 'AUD-D4-040', 1, 'COMMISSION_METER', '2026-10-01 03:36:00.000000', 'METER', 'MT-D4-006', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (41, 'AUD-D4-041', 1, 'COMMISSION_METER', '2026-10-01 03:37:00.000000', 'METER', 'MT-D4-007', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (42, 'AUD-D4-042', 1, 'COMMISSION_METER', '2026-10-01 03:38:00.000000', 'METER', 'MT-D4-008', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (43, 'AUD-D4-043', 1, 'COMMISSION_METER', '2026-10-01 03:39:00.000000', 'METER', 'MT-D4-009', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (44, 'AUD-D4-044', 1, 'COMMISSION_METER', '2026-10-01 03:40:00.000000', 'METER', 'MT-D4-010', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (45, 'AUD-D4-045', 1, 'COMMISSION_METER', '2026-10-01 03:41:00.000000', 'METER', 'MT-D4-011', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (46, 'AUD-D4-046', 1, 'COMMISSION_METER', '2026-10-01 03:42:00.000000', 'METER', 'MT-D4-012', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (47, 'AUD-D4-047', 1, 'COMMISSION_METER', '2026-10-01 03:43:00.000000', 'METER', 'MT-D4-013', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (48, 'AUD-D4-048', 1, 'COMMISSION_METER', '2026-10-01 03:44:00.000000', 'METER', 'MT-D4-014', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (49, 'AUD-D4-049', 1, 'COMMISSION_METER', '2026-10-01 03:45:00.000000', 'METER', 'MT-D4-015', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (50, 'AUD-D4-050', 1, 'COMMISSION_METER', '2026-10-01 03:46:00.000000', 'METER', 'MT-D4-016', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (51, 'AUD-D4-051', 1, 'COMMISSION_METER', '2026-10-01 03:47:00.000000', 'METER', 'MT-D4-017', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (52, 'AUD-D4-052', 1, 'COMMISSION_METER', '2026-10-01 03:48:00.000000', 'METER', 'MT-D4-018', NULL, 'Activated at the billing boundary with its first cumulative baseline.'),
    (53, 'AUD-D4-053', 1, 'PUBLISH_TARIFF', '2026-10-24 05:30:00.000000', 'TARIFF_VERSION', 'TV-D4-NOV', NULL, 'Four academic rate bands effective 2026-11-01.'),
    (54, 'AUD-D4-054', 2, 'RECORD_LATE_READING', '2026-11-01 12:41:00.000000', 'METER_READING', 'MT-D4-011/2026-10/CLOSING', 'The technician submitted the month-end observation the following day.', 'October month-end reading kept its original capture slot.'),
    (55, 'AUD-D4-055', 2, 'ISSUE_BILL', '2026-11-02 04:31:00.000000', 'BILL', 'B-D4-001', NULL, 'Pinned both readings and tariff version 1; INR 1825.00 posted.'),
    (56, 'AUD-D4-056', 2, 'ISSUE_BILL', '2026-11-02 04:32:00.000000', 'BILL', 'B-D4-002', NULL, 'Pinned both readings and tariff version 1; INR 100.00 posted.'),
    (57, 'AUD-D4-057', 2, 'ISSUE_BILL', '2026-11-02 04:33:00.000000', 'BILL', 'B-D4-003', NULL, 'Pinned both readings and tariff version 1; INR 400.00 posted.'),
    (58, 'AUD-D4-058', 2, 'ISSUE_BILL', '2026-11-02 04:34:00.000000', 'BILL', 'B-D4-004', NULL, 'Pinned both readings and tariff version 1; INR 850.00 posted.'),
    (59, 'AUD-D4-059', 2, 'ISSUE_BILL', '2026-11-02 04:35:00.000000', 'BILL', 'B-D4-005', NULL, 'Pinned both readings and tariff version 1; INR 1450.00 posted.'),
    (60, 'AUD-D4-060', 2, 'ISSUE_BILL', '2026-11-02 04:36:00.000000', 'BILL', 'B-D4-006', NULL, 'Pinned both readings and tariff version 1; INR 1457.50 posted.'),
    (61, 'AUD-D4-061', 2, 'ISSUE_BILL', '2026-11-02 04:37:00.000000', 'BILL', 'B-D4-007', NULL, 'Pinned both readings and tariff version 1; INR 302.28 posted.'),
    (62, 'AUD-D4-062', 2, 'ISSUE_BILL', '2026-11-02 04:38:00.000000', 'BILL', 'B-D4-008', NULL, 'Pinned both readings and tariff version 1; INR 4320.63 posted.'),
    (63, 'AUD-D4-063', 2, 'ISSUE_BILL', '2026-11-02 04:39:00.000000', 'BILL', 'B-D4-009', NULL, 'Pinned both readings and tariff version 1; INR 400.05 posted.'),
    (64, 'AUD-D4-064', 2, 'ISSUE_BILL', '2026-11-02 04:40:00.000000', 'BILL', 'B-D4-010', NULL, 'Pinned both readings and tariff version 1; INR 602.50 posted.'),
    (65, 'AUD-D4-065', 2, 'ISSUE_BILL', '2026-11-02 04:41:00.000000', 'BILL', 'B-D4-011', NULL, 'Pinned both readings and tariff version 1; INR 972.70 posted.'),
    (66, 'AUD-D4-066', 2, 'ISSUE_BILL', '2026-11-02 04:42:00.000000', 'BILL', 'B-D4-012', NULL, 'Pinned both readings and tariff version 1; INR 385.00 posted.'),
    (67, 'AUD-D4-067', 2, 'ISSUE_BILL', '2026-11-02 04:43:00.000000', 'BILL', 'B-D4-013', NULL, 'Pinned both readings and tariff version 1; INR 1903.94 posted.'),
    (68, 'AUD-D4-068', 2, 'ISSUE_BILL', '2026-11-02 04:44:00.000000', 'BILL', 'B-D4-014', NULL, 'Pinned both readings and tariff version 1; INR 244.00 posted.'),
    (69, 'AUD-D4-069', 2, 'ISSUE_BILL', '2026-11-02 04:45:00.000000', 'BILL', 'B-D4-015', NULL, 'Pinned both readings and tariff version 1; INR 1300.00 posted.'),
    (70, 'AUD-D4-070', 2, 'ISSUE_BILL', '2026-11-02 04:46:00.000000', 'BILL', 'B-D4-016', NULL, 'Pinned both readings and tariff version 1; INR 385.00 posted.'),
    (71, 'AUD-D4-071', 2, 'ISSUE_BILL', '2026-11-02 04:47:00.000000', 'BILL', 'B-D4-017', NULL, 'Pinned both readings and tariff version 1; INR 1030.00 posted.'),
    (72, 'AUD-D4-072', 2, 'ISSUE_BILL', '2026-11-02 04:48:00.000000', 'BILL', 'B-D4-018', NULL, 'Pinned both readings and tariff version 1; INR 100.02 posted.'),
    (73, 'AUD-D4-073', 11, 'POST_PAYMENT', '2026-11-02 09:39:00.000000', 'PAYMENT', 'PAY-D4-001', NULL, 'Posted INR 400.05 on B-D4-009 and created a simulated receipt.'),
    (74, 'AUD-D4-074', 6, 'POST_PAYMENT', '2026-11-05 09:34:00.000000', 'PAYMENT', 'PAY-D4-002', NULL, 'Posted INR 283.33 on B-D4-004 and created a simulated receipt.'),
    (75, 'AUD-D4-075', 3, 'OPEN_COMPLAINT', '2026-11-08 03:30:00.000000', 'COMPLAINT', 'CMP-D4-001', NULL, 'Opened with bill context.'),
    (76, 'AUD-D4-076', 1, 'POST_PAYMENT', '2026-11-08 09:37:00.000000', 'PAYMENT', 'PAY-D4-003', NULL, 'Posted INR 100.76 on B-D4-007 and created a simulated receipt.'),
    (77, 'AUD-D4-077', 3, 'REOPEN_COMPLAINT', '2026-11-08 12:30:00.000000', 'COMPLAINT', 'CMP-D4-001', 'Please explain how the final 50 kWh was identified from the closing reading.', 'Case returned to active review.'),
    (78, 'AUD-D4-078', 4, 'OPEN_COMPLAINT', '2026-11-09 03:30:00.000000', 'COMPLAINT', 'CMP-D4-002', NULL, 'Opened with meter context.'),
    (79, 'AUD-D4-079', 4, 'POST_PAYMENT', '2026-11-09 09:32:00.000000', 'PAYMENT', 'PAY-D4-004', NULL, 'Posted INR 100.00 on B-D4-002 and created a simulated receipt.'),
    (80, 'AUD-D4-080', 7, 'POST_PAYMENT', '2026-11-09 09:35:00.000000', 'PAYMENT', 'PAY-D4-005', NULL, 'Posted INR 483.33 on B-D4-005 and created a simulated receipt.'),
    (81, 'AUD-D4-081', 5, 'OPEN_COMPLAINT', '2026-11-10 03:30:00.000000', 'COMPLAINT', 'CMP-D4-003', NULL, 'Opened with consumer context.'),
    (82, 'AUD-D4-082', 3, 'POST_PAYMENT', '2026-11-10 09:31:00.000000', 'PAYMENT', 'PAY-D4-006', NULL, 'Posted INR 1825.00 on B-D4-001 and created a simulated receipt.'),
    (83, 'AUD-D4-083', 3, 'POST_PAYMENT', '2026-11-10 09:46:00.000000', 'PAYMENT', 'PAY-D4-007', NULL, 'Posted INR 128.33 on B-D4-016 and created a simulated receipt.'),
    (84, 'AUD-D4-084', 6, 'OPEN_COMPLAINT', '2026-11-11 03:30:00.000000', 'COMPLAINT', 'CMP-D4-004', NULL, 'Opened with bill context.'),
    (85, 'AUD-D4-085', 10, 'POST_PAYMENT', '2026-11-11 09:38:00.000000', 'PAYMENT', 'PAY-D4-008', NULL, 'Posted INR 1440.21 on B-D4-008 and created a simulated receipt.'),
    (86, 'AUD-D4-086', 7, 'OPEN_COMPLAINT', '2026-11-12 03:30:00.000000', 'COMPLAINT', 'CMP-D4-005', NULL, 'Opened with meter context.'),
    (87, 'AUD-D4-087', 17, 'POST_PAYMENT', '2026-11-12 09:45:00.000000', 'PAYMENT', 'PAY-D4-009', NULL, 'Posted INR 1300.00 on B-D4-015 and created a simulated receipt.'),
    (88, 'AUD-D4-088', 9, 'POST_PAYMENT', '2026-11-14 09:37:00.000000', 'PAYMENT', 'PAY-D4-010', NULL, 'Posted INR 201.52 on B-D4-007 and created a simulated receipt.'),
    (89, 'AUD-D4-089', 9, 'OPEN_COMPLAINT', '2026-11-15 03:30:00.000000', 'COMPLAINT', 'CMP-D4-007', NULL, 'Opened with bill context.'),
    (90, 'AUD-D4-090', 12, 'POST_PAYMENT', '2026-11-16 09:40:00.000000', 'PAYMENT', 'PAY-D4-011', NULL, 'Posted INR 200.83 on B-D4-010 and created a simulated receipt.'),
    (91, 'AUD-D4-091', 10, 'OPEN_COMPLAINT', '2026-11-17 03:30:00.000000', 'COMPLAINT', 'CMP-D4-008', NULL, 'Opened with meter context.'),
    (92, 'AUD-D4-092', 14, 'POST_PAYMENT', '2026-11-17 09:42:00.000000', 'PAYMENT', 'PAY-D4-012', NULL, 'Posted INR 385.00 on B-D4-012 and created a simulated receipt.'),
    (93, 'AUD-D4-093', 2, 'REOPEN_COMPLAINT', '2026-11-17 12:30:00.000000', 'COMPLAINT', 'CMP-D4-008', 'Please recheck the same register after the cabinet lighting was restored.', 'Case returned to active review.'),
    (94, 'AUD-D4-094', 5, 'POST_PAYMENT', '2026-11-18 09:33:00.000000', 'PAYMENT', 'PAY-D4-013', NULL, 'Posted INR 400.00 on B-D4-003 and created a simulated receipt.'),
    (95, 'AUD-D4-095', 11, 'OPEN_COMPLAINT', '2026-11-19 03:30:00.000000', 'COMPLAINT', 'CMP-D4-009', NULL, 'Opened with consumer context.'),
    (96, 'AUD-D4-096', 6, 'POST_PAYMENT', '2026-11-20 09:34:00.000000', 'PAYMENT', 'PAY-D4-014', NULL, 'Posted INR 566.67 on B-D4-004 and created a simulated receipt.'),
    (97, 'AUD-D4-097', 8, 'POST_PAYMENT', '2026-11-20 09:36:00.000000', 'PAYMENT', 'PAY-D4-015', NULL, 'Posted INR 364.37 on B-D4-006 and created a simulated receipt.'),
    (98, 'AUD-D4-098', 8, 'OPEN_COMPLAINT', '2026-11-22 03:30:00.000000', 'COMPLAINT', 'CMP-D4-006', NULL, 'Opened with consumer context.'),
    (99, 'AUD-D4-099', 13, 'OPEN_COMPLAINT', '2026-11-24 03:30:00.000000', 'COMPLAINT', 'CMP-D4-011', NULL, 'Opened with meter context.'),
    (100, 'AUD-D4-100', 15, 'POST_PAYMENT', '2026-11-24 09:43:00.000000', 'PAYMENT', 'PAY-D4-016', NULL, 'Posted INR 475.98 on B-D4-013 and created a simulated receipt.'),
    (101, 'AUD-D4-101', 14, 'OPEN_COMPLAINT', '2026-11-25 03:30:00.000000', 'COMPLAINT', 'CMP-D4-012', NULL, 'Opened with consumer context.'),
    (102, 'AUD-D4-102', 10, 'POST_PAYMENT', '2026-11-25 09:38:00.000000', 'PAYMENT', 'PAY-D4-017', NULL, 'Posted INR 1080.15 on B-D4-008 and created a simulated receipt.'),
    (103, 'AUD-D4-103', 16, 'OPEN_COMPLAINT', '2026-11-27 03:30:00.000000', 'COMPLAINT', 'CMP-D4-014', NULL, 'Opened with meter context.'),
    (104, 'AUD-D4-104', 17, 'OPEN_COMPLAINT', '2026-11-28 03:30:00.000000', 'COMPLAINT', 'CMP-D4-015', NULL, 'Opened with consumer context.'),
    (105, 'AUD-D4-105', 3, 'OPEN_COMPLAINT', '2026-11-29 03:30:00.000000', 'COMPLAINT', 'CMP-D4-016', NULL, 'Opened with bill context.'),
    (106, 'AUD-D4-106', 4, 'POST_PAYMENT', '2026-11-30 09:47:00.000000', 'PAYMENT', 'PAY-D4-018', NULL, 'Posted INR 1030.00 on B-D4-017 and created a simulated receipt.'),
    (107, 'AUD-D4-107', 2, 'ISSUE_BILL', '2026-12-02 04:31:00.000000', 'BILL', 'B-D4-019', NULL, 'Pinned both readings and tariff version 2; INR 814.00 posted.'),
    (108, 'AUD-D4-108', 2, 'ISSUE_BILL', '2026-12-02 04:32:00.000000', 'BILL', 'B-D4-020', NULL, 'Pinned both readings and tariff version 2; INR 110.00 posted.'),
    (109, 'AUD-D4-109', 2, 'ISSUE_BILL', '2026-12-02 04:33:00.000000', 'BILL', 'B-D4-021', NULL, 'Pinned both readings and tariff version 2; INR 398.00 posted.'),
    (110, 'AUD-D4-110', 2, 'ISSUE_BILL', '2026-12-02 04:34:00.000000', 'BILL', 'B-D4-022', NULL, 'Pinned both readings and tariff version 2; INR 430.00 posted.'),
    (111, 'AUD-D4-111', 2, 'ISSUE_BILL', '2026-12-02 04:35:00.000000', 'BILL', 'B-D4-023', NULL, 'Pinned both readings and tariff version 2; INR 910.00 posted.'),
    (112, 'AUD-D4-112', 2, 'ISSUE_BILL', '2026-12-02 04:36:00.000000', 'BILL', 'B-D4-024', NULL, 'Pinned both readings and tariff version 2; INR 1530.00 posted.'),
    (113, 'AUD-D4-113', 2, 'ISSUE_BILL', '2026-12-02 04:37:00.000000', 'BILL', 'B-D4-025', NULL, 'Pinned both readings and tariff version 2; INR 1549.50 posted.'),
    (114, 'AUD-D4-114', 2, 'ISSUE_BILL', '2026-12-02 04:38:00.000000', 'BILL', 'B-D4-026', NULL, 'Pinned both readings and tariff version 2; INR 8072.21 posted.'),
    (115, 'AUD-D4-115', 2, 'ISSUE_BILL', '2026-12-02 04:39:00.000000', 'BILL', 'B-D4-027', NULL, 'Pinned both readings and tariff version 2; INR 526.00 posted.'),
    (116, 'AUD-D4-116', 2, 'ISSUE_BILL', '2026-12-02 04:40:00.000000', 'BILL', 'B-D4-028', NULL, 'Pinned both readings and tariff version 2; INR 110.02 posted.'),
    (117, 'AUD-D4-117', 2, 'ISSUE_BILL', '2026-12-02 04:41:00.000000', 'BILL', 'B-D4-029', NULL, 'Pinned both readings and tariff version 2; INR 1220.78 posted.'),
    (118, 'AUD-D4-118', 2, 'ISSUE_BILL', '2026-12-02 04:42:00.000000', 'BILL', 'B-D4-030', NULL, 'Pinned both readings and tariff version 2; INR 2041.88 posted.'),
    (119, 'AUD-D4-119', 2, 'ISSUE_BILL', '2026-12-02 04:43:00.000000', 'BILL', 'B-D4-031', NULL, 'Pinned both readings and tariff version 2; INR 2740.95 posted.'),
    (120, 'AUD-D4-120', 2, 'ISSUE_BILL', '2026-12-02 04:44:00.000000', 'BILL', 'B-D4-032', NULL, 'Pinned both readings and tariff version 2; INR 1530.00 posted.'),
    (121, 'AUD-D4-121', 2, 'ISSUE_BILL', '2026-12-02 04:45:00.000000', 'BILL', 'B-D4-033', NULL, 'Pinned both readings and tariff version 2; INR 414.00 posted.'),
    (122, 'AUD-D4-122', 2, 'ISSUE_BILL', '2026-12-02 04:46:00.000000', 'BILL', 'B-D4-034', NULL, 'Pinned both readings and tariff version 2; INR 718.00 posted.'),
    (123, 'AUD-D4-123', 2, 'ISSUE_BILL', '2026-12-02 04:47:00.000000', 'BILL', 'B-D4-035', NULL, 'Pinned both readings and tariff version 2; INR 1530.00 posted.'),
    (124, 'AUD-D4-124', 2, 'ISSUE_BILL', '2026-12-02 04:48:00.000000', 'BILL', 'B-D4-036', NULL, 'Pinned both readings and tariff version 2; INR 646.00 posted.'),
    (125, 'AUD-D4-125', 12, 'OPEN_COMPLAINT', '2026-12-03 03:30:00.000000', 'COMPLAINT', 'CMP-D4-010', NULL, 'Opened with bill context.'),
    (126, 'AUD-D4-126', 5, 'POST_PAYMENT', '2026-12-03 09:33:00.000000', 'PAYMENT', 'PAY-D4-019', NULL, 'Posted INR 398.00 on B-D4-021 and created a simulated receipt.'),
    (127, 'AUD-D4-127', 8, 'POST_PAYMENT', '2026-12-03 09:36:00.000000', 'PAYMENT', 'PAY-D4-020', NULL, 'Posted INR 382.50 on B-D4-024 and created a simulated receipt.'),
    (128, 'AUD-D4-128', 11, 'POST_PAYMENT', '2026-12-03 09:39:00.000000', 'PAYMENT', 'PAY-D4-021', NULL, 'Posted INR 526.00 on B-D4-027 and created a simulated receipt.'),
    (129, 'AUD-D4-129', 1, 'POST_PAYMENT', '2026-12-03 09:47:00.000000', 'PAYMENT', 'PAY-D4-022', NULL, 'Posted INR 382.50 on B-D4-035 and created a simulated receipt.'),
    (130, 'AUD-D4-130', 15, 'OPEN_COMPLAINT', '2026-12-04 03:30:00.000000', 'COMPLAINT', 'CMP-D4-013', NULL, 'Opened with bill context.'),
    (131, 'AUD-D4-131', 4, 'OPEN_COMPLAINT', '2026-12-04 03:30:00.000000', 'COMPLAINT', 'CMP-D4-017', NULL, 'Opened with meter context.'),
    (132, 'AUD-D4-132', 1, 'DEACTIVATE_CONSUMER', '2026-12-04 04:30:00.000000', 'CONSUMER', 'CV-D4-018', 'The prospective consumer withdrew the service enquiry.', 'Unused profile made inactive after checking dependencies.'),
    (133, 'AUD-D4-133', 1, 'POST_PAYMENT', '2026-12-04 09:31:00.000000', 'PAYMENT', 'PAY-D4-023', NULL, 'Posted INR 814.00 on B-D4-019 and created a simulated receipt.'),
    (134, 'AUD-D4-134', 7, 'POST_PAYMENT', '2026-12-04 09:35:00.000000', 'PAYMENT', 'PAY-D4-024', NULL, 'Posted INR 303.33 on B-D4-023 and created a simulated receipt.'),
    (135, 'AUD-D4-135', 10, 'POST_PAYMENT', '2026-12-04 09:38:00.000000', 'PAYMENT', 'PAY-D4-025', NULL, 'Posted INR 2018.05 on B-D4-026 and created a simulated receipt.'),
    (136, 'AUD-D4-136', 16, 'POST_PAYMENT', '2026-12-04 09:44:00.000000', 'PAYMENT', 'PAY-D4-026', NULL, 'Posted INR 510.00 on B-D4-032 and created a simulated receipt.'),
    (137, 'AUD-D4-137', 2, 'OPEN_COMPLAINT', '2026-12-05 03:30:00.000000', 'COMPLAINT', 'CMP-D4-018', NULL, 'Opened with consumer context.'),
    (138, 'AUD-D4-138', 4, 'POST_PAYMENT', '2026-12-05 09:32:00.000000', 'PAYMENT', 'PAY-D4-027', NULL, 'Posted INR 36.66 on B-D4-020 and created a simulated receipt.'),
    (139, 'AUD-D4-139', 1, 'POST_PAYMENT', '2026-12-05 09:35:00.000000', 'PAYMENT', 'PAY-D4-028', NULL, 'Posted INR 606.67 on B-D4-023 and created a simulated receipt.'),
    (140, 'AUD-D4-140', 9, 'POST_PAYMENT', '2026-12-05 09:37:00.000000', 'PAYMENT', 'PAY-D4-029', NULL, 'Posted INR 1549.50 on B-D4-025 and created a simulated receipt.'),
    (141, 'AUD-D4-141', 13, 'POST_PAYMENT', '2026-12-05 09:41:00.000000', 'PAYMENT', 'PAY-D4-030', NULL, 'Posted INR 406.92 on B-D4-029 and created a simulated receipt.'),
    (142, 'AUD-D4-142', 14, 'POST_PAYMENT', '2026-12-05 09:42:00.000000', 'PAYMENT', 'PAY-D4-031', NULL, 'Posted INR 2041.88 on B-D4-030 and created a simulated receipt.'),
    (143, 'AUD-D4-143', 5, 'POST_PAYMENT', '2026-12-05 09:48:00.000000', 'PAYMENT', 'PAY-D4-032', NULL, 'Posted INR 646.00 on B-D4-036 and created a simulated receipt.'),
    (144, 'AUD-D4-144', 1, 'ISSUE_INVITATION', '2026-12-06 03:30:00.000000', 'ENROLLMENT_INVITATION', 'INV-D4-018', NULL, 'Invitation issued for CV-D4-016.');

COMMIT;

-- ============================================================================
-- Section 05 | Dataset verification
-- ============================================================================
-- Each count is taken at the grain of its own relation. Expected total: 532.
WITH fixture_counts AS (
    SELECT 'consumers' AS relation_name, COUNT(*) AS record_count FROM consumers
    UNION ALL
    SELECT 'user_accounts' AS relation_name, COUNT(*) AS record_count FROM user_accounts
    UNION ALL
    SELECT 'enrollment_invitations' AS relation_name, COUNT(*) AS record_count FROM enrollment_invitations
    UNION ALL
    SELECT 'meters' AS relation_name, COUNT(*) AS record_count FROM meters
    UNION ALL
    SELECT 'meter_readings' AS relation_name, COUNT(*) AS record_count FROM meter_readings
    UNION ALL
    SELECT 'tariff_versions' AS relation_name, COUNT(*) AS record_count FROM tariff_versions
    UNION ALL
    SELECT 'tariff_slabs' AS relation_name, COUNT(*) AS record_count FROM tariff_slabs
    UNION ALL
    SELECT 'bills' AS relation_name, COUNT(*) AS record_count FROM bills
    UNION ALL
    SELECT 'bill_items' AS relation_name, COUNT(*) AS record_count FROM bill_items
    UNION ALL
    SELECT 'payments' AS relation_name, COUNT(*) AS record_count FROM payments
    UNION ALL
    SELECT 'complaints' AS relation_name, COUNT(*) AS record_count FROM complaints
    UNION ALL
    SELECT 'complaint_events' AS relation_name, COUNT(*) AS record_count FROM complaint_events
    UNION ALL
    SELECT 'audit_events' AS relation_name, COUNT(*) AS record_count FROM audit_events
)
SELECT relation_name, record_count FROM fixture_counts
UNION ALL
SELECT 'TOTAL', SUM(record_count) FROM fixture_counts;

-- Verify pinned readings and the applied tariff lineage. Both counts are zero.
SELECT 'pinned reading belongs to another meter' AS check_name, COUNT(*) AS violations
FROM bills AS b
JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
WHERE opening.meter_id <> b.meter_id OR closing.meter_id <> b.meter_id
UNION ALL
SELECT 'energy line uses another tariff version', COUNT(*)
FROM bill_items AS i
JOIN bills AS b ON b.bill_id = i.bill_id
JOIN tariff_slabs AS s ON s.slab_id = i.slab_id
WHERE s.tariff_version_id <> b.tariff_version_id;

-- D4 independently recomputes allocations and rounded line charges.
-- Read-only secondary D4 check. Run against an already loaded demo schema.
-- MySQL independently prices its stored DECIMAL inputs and compares every line.
WITH pinned AS (
    SELECT b.bill_id, b.tariff_version_id, b.posted_total_inr, t.configured_fixed_inr,
           closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh
    FROM bills AS b
    JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
    JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
    JOIN tariff_versions AS t ON t.tariff_version_id = b.tariff_version_id
),
allocated AS (
    SELECT p.bill_id, s.slab_id, s.rate_inr_per_kwh,
           GREATEST(0.000, LEAST(p.consumption_kwh, COALESCE(s.upper_kwh, p.consumption_kwh)) - s.lower_kwh) AS kwh
    FROM pinned AS p
    JOIN tariff_slabs AS s ON s.tariff_version_id = p.tariff_version_id
),
expected_lines AS (
    SELECT bill_id, NULL AS slab_id, configured_fixed_inr AS amount FROM pinned
    UNION ALL
    SELECT bill_id, slab_id, ROUND(kwh * rate_inr_per_kwh, 2) FROM allocated WHERE kwh > 0
),
expected_totals AS (
    SELECT bill_id, SUM(amount) AS total FROM expected_lines GROUP BY bill_id
),
allocations AS (
    SELECT bill_id, SUM(kwh) AS kwh FROM allocated GROUP BY bill_id
),
payments_by_bill AS (
    SELECT bill_id, SUM(posted_inr) AS paid FROM payments GROUP BY bill_id
)
SELECT 'bill items with a missing or wrong amount' AS check_name, COUNT(*) AS violations
FROM expected_lines AS x
LEFT JOIN bill_items AS i ON i.bill_id = x.bill_id AND i.slab_id <=> x.slab_id
WHERE i.line_no IS NULL OR i.posted_line_inr <> x.amount
UNION ALL
SELECT 'unexpected bill items', COUNT(*)
FROM bill_items AS i
LEFT JOIN expected_lines AS x ON x.bill_id = i.bill_id AND x.slab_id <=> i.slab_id
WHERE x.bill_id IS NULL
UNION ALL
SELECT 'usage not fully allocated', COUNT(*)
FROM pinned AS p
LEFT JOIN allocations AS a ON a.bill_id = p.bill_id
WHERE a.bill_id IS NULL OR p.consumption_kwh <> a.kwh
UNION ALL
SELECT 'bill totals that differ from the recomputed sums', COUNT(*)
FROM pinned AS p
LEFT JOIN expected_totals AS e ON e.bill_id = p.bill_id
WHERE e.bill_id IS NULL OR p.posted_total_inr <> e.total
UNION ALL
SELECT 'negative outstanding balances', COUNT(*)
FROM pinned AS p
LEFT JOIN payments_by_bill AS paid ON paid.bill_id = p.bill_id
WHERE p.posted_total_inr < COALESCE(paid.paid, 0)
UNION ALL
SELECT 'reserved D5 reference unexpectedly present', COUNT(*)
FROM consumers WHERE consumer_ref = 'CV-D5-CRUD';

-- This is a ledger control total, separate from the assessed customer queries.
SELECT (SELECT COUNT(*) FROM bills) AS bills,
       (SELECT COUNT(*) FROM bill_items) AS bill_items,
       (SELECT COUNT(*) FROM payments) AS payments,
       (SELECT SUM(posted_total_inr) FROM bills) AS billed_inr,
       (SELECT SUM(posted_inr) FROM payments) AS paid_inr,
       (SELECT SUM(posted_total_inr) FROM bills) - (SELECT SUM(posted_inr) FROM payments) AS outstanding_inr;

-- ============================================================================
-- Section 06 | Eight assessed SQL demonstrations
-- ============================================================================
-- VoltLedger D5 | Eight assessed queries for an approved, seeded schema.
-- Run in a dedicated connection with stop-on-error. Q01-Q03 share a rollback transaction.
-- Supporting SELECTs show mutation evidence and do not add to the eight assessed queries.
SET SESSION time_zone = '+00:00';

-- INSERT one disposable profile and show its ACTIVE default. Expected: one row.
SELECT 'Q01' AS assessed_query;
-- Q01 | Register one synthetic consumer
-- Start Q01-Q03 in a dedicated session. Q03 ends this transaction.
-- Capture ROW_COUNT() on the line immediately after the mutation.
SET @voltledger_d5_consumer_id = NULL;
START TRANSACTION;

INSERT INTO consumers (consumer_ref, display_name, contact_phone)
VALUES ('CV-D5-CRUD', 'Ila Meravan', '+1-202-555-0100');
SET @voltledger_d5_inserted_rows = ROW_COUNT();
SET @voltledger_d5_consumer_id = IF(@voltledger_d5_inserted_rows = 1, LAST_INSERT_ID(), NULL);

-- Supporting verification of the affected row and applied default.
SELECT @voltledger_d5_inserted_rows AS inserted_rows,
       consumer_id, consumer_ref, display_name AS consumer_name, contact_phone, operational_state
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;

-- UPDATE the same profile and show both phone values. Expected: one changed row.
SELECT 'Q02' AS assessed_query;
-- Q02 | Update the registered consumer's contact number
-- Continue in the Q01 session. Keep the default state and persisted identity.
SET @voltledger_d5_old_phone = (
    SELECT contact_phone
    FROM consumers
    WHERE consumer_ref = 'CV-D5-CRUD'
      AND consumer_id = @voltledger_d5_consumer_id
);

-- Supporting verification before the change.
SELECT consumer_ref, @voltledger_d5_old_phone AS original_contact_phone
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;

UPDATE consumers
SET contact_phone = '+1-202-555-0101'
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id
  AND contact_phone = '+1-202-555-0100';
SET @voltledger_d5_updated_rows = ROW_COUNT();

-- Supporting verification after the change.
SELECT @voltledger_d5_updated_rows AS updated_rows,
       consumer_id, consumer_ref, display_name AS consumer_name, operational_state,
       @voltledger_d5_old_phone AS previous_contact_phone, contact_phone AS updated_contact_phone
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;

-- DELETE the eligible unused profile and show its absence. Expected: one deleted, zero left.
SELECT 'Q03' AS assessed_query;
-- Q03 | Delete the same unused consumer
-- Direct dependency checks cover historical enrollment and all indirect meter-owned data.
-- Supporting verification of eligibility before DELETE.
SELECT c.consumer_ref, c.operational_state,
       (SELECT COUNT(*) FROM user_accounts AS a WHERE a.consumer_id = c.consumer_id) AS account_count,
       (SELECT COUNT(*) FROM enrollment_invitations AS i WHERE i.consumer_id = c.consumer_id) AS invitation_count,
       (SELECT COUNT(*) FROM meters AS m WHERE m.consumer_id = c.consumer_id) AS meter_count,
       (SELECT COUNT(*) FROM complaints AS q WHERE q.general_consumer_id = c.consumer_id) AS direct_complaint_count
FROM consumers AS c
WHERE c.consumer_ref = 'CV-D5-CRUD'
  AND c.consumer_id = @voltledger_d5_consumer_id;

DELETE FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id
  AND operational_state = 'ACTIVE'
  AND NOT EXISTS (SELECT 1 FROM user_accounts AS a WHERE a.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM enrollment_invitations AS i WHERE i.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM meters AS m WHERE m.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM complaints AS q WHERE q.general_consumer_id = consumers.consumer_id);
SET @voltledger_d5_deleted_rows = ROW_COUNT();

-- Verify the effect of DELETE before ending the transaction.
SELECT @voltledger_d5_deleted_rows AS deleted_rows,
       COUNT(*) AS remaining_demo_rows
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD';

ROLLBACK;
SET @voltledger_d5_consumer_id = NULL;

-- INNER JOIN billed meters, inputs and tariffs. Expected: 36 historical bills.
SELECT 'Q04' AS assessed_query;
-- Q04 | Trace each issued bill to its consumer, meter, recorded inputs and tariff.
SELECT b.bill_ref, c.consumer_ref, c.display_name AS consumer_name,
       m.serial_number AS meter_serial, b.billing_month,
       opening.cumulative_kwh AS opening_kwh, closing.cumulative_kwh AS closing_kwh,
       closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh,
       t.version_ref AS tariff_version, b.posted_total_inr AS billed_inr, b.due_date
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
INNER JOIN tariff_versions AS t ON t.tariff_version_id = b.tariff_version_id
WHERE b.billing_month >= DATE '2026-10-01'
  AND b.billing_month < DATE '2026-12-01'
ORDER BY b.billing_month, c.consumer_ref, m.serial_number, b.bill_ref;

-- LEFT JOIN bill-level payments so unpaid bills remain. Expected: 20 outstanding bills.
SELECT 'Q05' AS assessed_query;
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

-- Compare each November meter-month to a scalar AVG. Expected: seven above 250.125 kWh.
SELECT 'Q06' AS assessed_query;
-- Q06 | Find November meter-months above the same cohort's average usage.
WITH november_usage AS (
    SELECT b.bill_id, b.meter_id, b.billing_month,
           closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh
    FROM bills AS b
    INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
    INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
    WHERE b.billing_month = DATE '2026-11-01'
),
compared AS (
    SELECT meter_id, bill_id, billing_month, consumption_kwh,
           (SELECT AVG(CAST(consumption_kwh AS DECIMAL(32, 12)))
            FROM november_usage) AS cohort_average_kwh
    FROM november_usage
)
SELECT c.display_name AS consumer_name, m.serial_number AS meter_serial,
       u.billing_month, u.consumption_kwh,
       ROUND(u.cohort_average_kwh, 3) AS cohort_average_kwh
FROM compared AS u
INNER JOIN meters AS m ON m.meter_id = u.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
WHERE u.consumption_kwh > u.cohort_average_kwh
ORDER BY u.consumption_kwh DESC, m.serial_number, u.bill_id;

-- Use correlated EXISTS for current unresolved cases. Expected: eight distinct owners.
SELECT 'Q07' AS assessed_query;
-- Q07 | Find consumers with at least one unresolved case at the fixed cutoff.
-- The three complaint anchors are mutually exclusive. The greatest sequence is current.
SELECT c.consumer_ref, c.display_name AS consumer_name
FROM consumers AS c
WHERE EXISTS (
    SELECT 1
    FROM complaints AS q
    LEFT JOIN meters AS context_meter ON context_meter.meter_id = q.context_meter_id
    LEFT JOIN bills AS context_bill ON context_bill.bill_id = q.context_bill_id
    LEFT JOIN meters AS bill_meter ON bill_meter.meter_id = context_bill.meter_id
    INNER JOIN complaint_events AS current_event
        ON current_event.complaint_id = q.complaint_id
       AND current_event.event_seq = (
           SELECT MAX(e.event_seq)
           FROM complaint_events AS e
           WHERE e.complaint_id = q.complaint_id
             AND e.event_at <= TIMESTAMP '2026-12-06 06:30:00'
       )
    WHERE COALESCE(q.general_consumer_id, context_meter.consumer_id, bill_meter.consumer_id) = c.consumer_id
      AND current_event.new_status IN ('OPEN', 'IN_PROGRESS')
)
ORDER BY c.consumer_ref;

-- Use GROUP BY and HAVING for November consumer totals. Expected: five above 300 kWh.
SELECT 'Q08' AS assessed_query;
-- Q08 | Find consumers whose combined metered November usage exceeds 300 kWh.
SELECT c.consumer_ref, c.display_name AS consumer_name,
       COUNT(DISTINCT b.meter_id) AS billed_meters,
       SUM(closing.cumulative_kwh - opening.cumulative_kwh) AS total_consumption_kwh,
       SUM(b.posted_total_inr) AS total_billed_inr
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
WHERE b.billing_month = DATE '2026-11-01'
GROUP BY c.consumer_id, c.consumer_ref, c.display_name
HAVING SUM(closing.cumulative_kwh - opening.cumulative_kwh) > 300.000
ORDER BY total_consumption_kwh DESC, c.consumer_ref;

-- ============================================================================
-- Section 07 | O01 index optimization
-- ============================================================================
-- The identical query runs before and after the one experimental DDL change.
-- The fixed UTC range is 19 November 2026 18:30 inclusive to
-- 20 November 2026 18:30 exclusive, or the Asia/Kolkata day of 20 November.
-- The original MySQL 8.4.13 run measured ALL (32 actual rows) and then range
-- (two actual rows). The selected plan can vary with version and statistics.
-- Both collection results should be two payments totaling INR 931.04.
-- Q03 rolled back before this section. Index DDL implicitly commits.
-- Run through the cleanup. Only the index created below is removed.

SELECT 'O01_01_BEFORE' AS optimization_phase;
ANALYZE TABLE payments;
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

EXPLAIN FORMAT=TRADITIONAL
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

EXPLAIN ANALYZE
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00'
INTO @d9_before_payments, @d9_before_inr;

SELECT 'O01_02_CREATE_INDEX' AS optimization_phase;
CREATE INDEX ix_payments_posted_at ON payments (posted_at);
SHOW INDEX FROM payments WHERE Key_name = 'ix_payments_posted_at';

SELECT 'O01_03_AFTER' AS optimization_phase;
ANALYZE TABLE payments;
EXPLAIN FORMAT=TRADITIONAL
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

EXPLAIN ANALYZE
SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00';

SELECT COUNT(*) AS payment_count,
       COALESCE(SUM(posted_inr), 0.00) AS revenue_inr
FROM payments
WHERE posted_at >= TIMESTAMP '2026-11-19 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-20 18:30:00'
INTO @d9_after_payments, @d9_after_inr;

SELECT 'O01_04_COMPARE' AS optimization_phase;
SELECT @d9_before_payments AS before_payments, @d9_before_inr AS before_inr,
       @d9_after_payments AS after_payments, @d9_after_inr AS after_inr,
       CASE WHEN @d9_before_payments = @d9_after_payments
                 AND @d9_before_inr = @d9_after_inr
            THEN 'MATCH' ELSE 'CHECK' END AS result_comparison;

DROP INDEX ix_payments_posted_at ON payments;

-- ============================================================================
-- Section 08 | Final verification
-- ============================================================================
SELECT
    (SELECT COUNT(*) FROM information_schema.TABLES
     WHERE TABLE_SCHEMA = DATABASE() AND TABLE_TYPE = 'BASE TABLE')
    AS schema_tables,
    (SELECT COUNT(*) FROM information_schema.COLUMNS
     WHERE TABLE_SCHEMA = DATABASE()) AS logical_columns,
    (SELECT COUNT(*) FROM information_schema.REFERENTIAL_CONSTRAINTS
     WHERE CONSTRAINT_SCHEMA = DATABASE()) AS foreign_keys,
    (SELECT COUNT(*) FROM information_schema.TABLE_CONSTRAINTS
     WHERE TABLE_SCHEMA = DATABASE() AND CONSTRAINT_TYPE = 'CHECK' AND ENFORCED = 'YES')
    AS enforced_checks
INTO @d9_tables, @d9_columns, @d9_foreign_keys, @d9_checks;

WITH fixture_counts AS (
    SELECT 'consumers' AS relation_name, COUNT(*) AS record_count FROM consumers
    UNION ALL
    SELECT 'user_accounts' AS relation_name, COUNT(*) AS record_count FROM user_accounts
    UNION ALL
    SELECT 'enrollment_invitations' AS relation_name, COUNT(*) AS record_count FROM enrollment_invitations
    UNION ALL
    SELECT 'meters' AS relation_name, COUNT(*) AS record_count FROM meters
    UNION ALL
    SELECT 'meter_readings' AS relation_name, COUNT(*) AS record_count FROM meter_readings
    UNION ALL
    SELECT 'tariff_versions' AS relation_name, COUNT(*) AS record_count FROM tariff_versions
    UNION ALL
    SELECT 'tariff_slabs' AS relation_name, COUNT(*) AS record_count FROM tariff_slabs
    UNION ALL
    SELECT 'bills' AS relation_name, COUNT(*) AS record_count FROM bills
    UNION ALL
    SELECT 'bill_items' AS relation_name, COUNT(*) AS record_count FROM bill_items
    UNION ALL
    SELECT 'payments' AS relation_name, COUNT(*) AS record_count FROM payments
    UNION ALL
    SELECT 'complaints' AS relation_name, COUNT(*) AS record_count FROM complaints
    UNION ALL
    SELECT 'complaint_events' AS relation_name, COUNT(*) AS record_count FROM complaint_events
    UNION ALL
    SELECT 'audit_events' AS relation_name, COUNT(*) AS record_count FROM audit_events
)
SELECT COUNT(*) AS checked_relations, SUM(record_count) AS total_records
FROM fixture_counts
INTO @d9_checked_relations, @d9_records;

-- Totals come from independent aggregates to avoid multiplying line or payment rows.
SELECT
    (SELECT COUNT(*) FROM payments),
    (SELECT SUM(posted_total_inr) FROM bills),
    (SELECT SUM(posted_inr) FROM payments),
    (SELECT COUNT(*) FROM consumers WHERE consumer_ref = 'CV-D5-CRUD'),
    (SELECT COUNT(*) FROM information_schema.STATISTICS
     WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payments'
       AND INDEX_NAME = 'ix_payments_posted_at')
INTO @d9_payment_rows, @d9_billed, @d9_paid, @d9_demo_rows, @d9_trial_index_rows;

SELECT @d9_tables AS tables, @d9_columns AS logical_columns,
       @d9_foreign_keys AS foreign_keys, @d9_checks AS enforced_checks,
       @d9_checked_relations AS counted_relations, @d9_records AS records,
       @d9_payment_rows AS payments, @d9_billed AS billed_inr, @d9_paid AS paid_inr,
       @d9_billed - @d9_paid AS outstanding_inr, @d9_demo_rows AS demo_rows,
       @d9_trial_index_rows AS trial_index_entries,
       @@SESSION.foreign_key_checks AS foreign_key_checks;

SET @d9_final_ok =
       @d9_tables = 13 AND @d9_columns = 88 AND @d9_foreign_keys = 21 AND @d9_checks = 21
       AND @d9_checked_relations = 13 AND @d9_records = 532 AND @d9_payment_rows = 32
       AND @d9_billed = 43319.96 AND @d9_paid = 21387.54
       AND @d9_billed - @d9_paid = 21932.42
       AND @d9_demo_rows = 0 AND @d9_trial_index_rows = 0 AND @@SESSION.foreign_key_checks = 1
       AND @d9_before_payments = 2 AND @d9_before_inr = 931.04
       AND @d9_after_payments = @d9_before_payments AND @d9_after_inr = @d9_before_inr
       AND @voltledger_d5_inserted_rows = 1 AND @voltledger_d5_updated_rows = 1
       AND @voltledger_d5_deleted_rows = 1;

-- PASS confirms the release controls after cleanup. A failed check raises an error.
SELECT JSON_UNQUOTE(JSON_EXTRACT(
    IF(@d9_final_ok, '"PASS"', 'D9_FINAL_VERIFICATION_FAILED'), '$'
)) AS final_verification;
