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
