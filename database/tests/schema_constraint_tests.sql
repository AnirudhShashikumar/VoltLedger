-- Run with run_schema_tests.py. Each negative case names the expected MySQL
-- error and the violated key, CHECK or column. Test writes are test-qualified.
SET SESSION time_zone = '+00:00';
START TRANSACTION;

INSERT INTO voltledger_test.consumers (consumer_id, consumer_ref, display_name) VALUES
    (1, 'D2-C1', 'Test consumer'), (2, 'D2-C2', 'Other consumer'), (3, 'D2-C3', 'Unused consumer');
INSERT INTO voltledger_test.user_accounts (account_id, account_ref, login_email, credential_verifier, consumer_id) VALUES
    (1, 'D2-A1', 'd2-admin@example.invalid', X'01', NULL),
    (2, 'D2-A2', 'd2-member@example.invalid', X'02', 1),
    (3, 'D2-A3', 'd2-other@example.invalid', X'03', NULL);
INSERT INTO voltledger_test.enrollment_invitations
    (invitation_id, invitation_ref, consumer_id, issuer_account_id, intended_login_email, token_verifier, issued_at, revoked_at, redeemed_at) VALUES
    (1, 'D2-I1', 1, 1, 'd2-member@example.invalid', UNHEX(SHA2('d2-fixture', 256)), '2026-01-01 01:00:00', NULL, '2026-01-01 02:00:00'),
    (2, 'D2-I2', 1, 1, 'd2-member@example.invalid', NULL, '2025-12-30 01:00:00', '2025-12-30 02:00:00', NULL),
    (3, 'D2-I3', 1, 1, 'd2-member@example.invalid', NULL, '2025-12-30 02:00:00', '2025-12-30 03:00:00', NULL);
INSERT INTO voltledger_test.meters (meter_id, serial_number, consumer_id, commissioned_from, retired_on) VALUES
    (1, 'D2-M1', 1, '2026-01-01', '2026-04-01'),
    (3, 'D2-M3', 2, NULL, NULL);
INSERT INTO voltledger_test.meters (meter_id, serial_number, consumer_id, commissioned_from, predecessor_meter_id)
    VALUES (2, 'D2-M2', 1, '2026-04-01', 1);
INSERT INTO voltledger_test.meter_readings
    (reading_id, meter_id, slot_month, reading_kind, cumulative_kwh, recorded_at) VALUES
    (1, 1, '2026-01-01', 'BASELINE', 100.000, '2026-01-01 01:00:00.123456'),
    (2, 1, '2026-01-01', 'CLOSING', 110.125, '2026-01-31 01:00:00'),
    (3, 1, '2026-02-01', 'CLOSING', 115.125, '2026-02-28 01:00:00'),
    (4, 1, '2026-03-01', 'CLOSING', 120.125, '2026-03-31 01:00:00'),
    (5, 2, '2026-04-01', 'BASELINE', 0.000, '2026-04-01 01:00:00');
INSERT INTO voltledger_test.tariff_versions
    (tariff_version_id, version_ref, version_name, effective_month, configured_fixed_inr, published_at) VALUES
    (1, 'D2-T1', 'Published test tariff', '2026-01-01', 10.00, '2025-12-30 12:00:00'),
    (2, 'D2-T2', 'Draft tariff', '2026-01-01', NULL, NULL),
    (3, 'D2-T3', 'Other draft tariff', '2026-01-01', 0.00, NULL);
INSERT INTO voltledger_test.tariff_slabs
    (slab_id, tariff_version_id, slab_no, lower_kwh, upper_kwh, rate_inr_per_kwh) VALUES
    (1, 1, 1, 0.000, 100.000, 2.0001), (2, 1, 2, 100.000, NULL, 3.0000);
INSERT INTO voltledger_test.bills
    (bill_id, bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id, tariff_version_id, due_date, posted_total_inr) VALUES
    (1, 'D2-B1', 1, '2026-01-01', 1, 2, 1, '2026-02-16', 30.25),
    (2, 'D2-B2', 1, '2026-02-01', 2, 3, 1, '2026-03-16', 20.00);
INSERT INTO voltledger_test.bill_items (bill_id, line_no, slab_id, posted_line_inr) VALUES
    (1, 1, NULL, 10.00), (1, 2, 1, 20.25), (2, 1, NULL, 10.00), (2, 2, 1, 10.00);
INSERT INTO voltledger_test.payments
    (payment_id, payment_ref, receipt_ref, bill_id, initiator_account_id, request_token, posted_inr, posted_at) VALUES
    (1, 'D2-P1', 'D2-RC1', 1, 1, X'01', 10.15, '2026-02-02 10:00:00'),
    (2, 'D2-P2', 'D2-RC2', 1, 2, X'01', 5.05, '2026-02-03 10:00:00');
INSERT INTO voltledger_test.complaints
    (complaint_id, complaint_ref, general_consumer_id, context_bill_id, context_meter_id, subject, description) VALUES
    (1, 'D2-Q1', 1, NULL, NULL, 'General case', 'General description'),
    (2, 'D2-Q2', NULL, 1, NULL, 'Bill case', 'Bill description'),
    (3, 'D2-Q3', NULL, NULL, 2, 'Meter case', 'Meter description');
INSERT INTO voltledger_test.complaint_events
    (complaint_id, event_seq, actor_account_id, new_status, event_at, event_note, note_visibility) VALUES
    (1, 1, 1, 'OPEN', '2026-02-03 10:00:00', NULL, NULL),
    (1, 2, 1, 'IN_PROGRESS', '2026-02-03 10:01:00', 'Reviewing case', 'INTERNAL'),
    (1, 3, 1, 'RESOLVED', '2026-02-03 10:02:00', 'Resolved case', 'CONSUMER');
INSERT INTO voltledger_test.audit_events (audit_ref, actor_account_id, action_code, occurred_at, target_kind, target_ref)
    VALUES ('D2-AUD1', 1, 'DELETE_UNUSED_CONSUMER', '2026-02-03 10:03:00', 'CONSUMER', 'D2-C3');

-- expect P01 | 0 | approved defaults and nullable FK uniqueness
SELECT CONCAT('D2:P01:', IF(
    (SELECT operational_state FROM voltledger_test.consumers WHERE consumer_id = 1) = 'ACTIVE'
    AND (SELECT access_state FROM voltledger_test.user_accounts WHERE account_id = 1) = 'ENABLED'
    AND (SELECT COUNT(*) FROM voltledger_test.user_accounts WHERE consumer_id IS NULL) = 2
    AND (SELECT COUNT(*) FROM voltledger_test.meters WHERE predecessor_meter_id IS NULL) = 2, 'PASS', 'FAIL'));

-- expect P02 | 0 | dated draft duplicates and multiple NULL invitation verifiers
SELECT CONCAT('D2:P02:', IF(
    (SELECT COUNT(*) FROM voltledger_test.tariff_versions WHERE effective_month = '2026-01-01') = 3
    AND (SELECT COUNT(*) FROM voltledger_test.enrollment_invitations WHERE token_verifier IS NULL) = 2, 'PASS', 'FAIL'));

-- expect P03 | 0 | distinct bill-reading roles and recursive predecessor
SELECT CONCAT('D2:P03:', IF(
    (SELECT b.opening_reading_id = a.closing_reading_id FROM voltledger_test.bills a
        JOIN voltledger_test.bills b ON a.bill_id = 1 AND b.bill_id = 2)
    AND (SELECT predecessor_meter_id FROM voltledger_test.meters WHERE meter_id = 2) = 1, 'PASS', 'FAIL'));

-- expect P04 | 0 | decimal and DATETIME(6) precision
SELECT CONCAT('D2:P04:', IF(
    (SELECT cumulative_kwh FROM voltledger_test.meter_readings WHERE reading_id = 2) = 110.125
    AND (SELECT MICROSECOND(recorded_at) FROM voltledger_test.meter_readings WHERE reading_id = 1) = 123456
    AND (SELECT rate_inr_per_kwh FROM voltledger_test.tariff_slabs WHERE slab_id = 1) = 2.0001
    AND (SELECT SUM(posted_inr) FROM voltledger_test.payments WHERE bill_id = 1) = 15.20, 'PASS', 'FAIL'));

-- expect P05 | 0 | alternate complaint paths and tokens scoped by actor
SELECT CONCAT('D2:P05:', IF(
    (SELECT COUNT(*) FROM voltledger_test.complaints) = 3
    AND (SELECT COUNT(*) FROM voltledger_test.payments WHERE request_token = X'01') = 2, 'PASS', 'FAIL'));

-- expect P06 | 0 | binary reference collation distinguishes case and allows generated ID
INSERT INTO voltledger_test.consumers (consumer_ref, display_name) VALUES ('d2-c1', 'Binary reference');
SELECT CONCAT('D2:P06:', IF(
    LAST_INSERT_ID() > 3 AND (SELECT COUNT(*) FROM voltledger_test.consumers WHERE consumer_ref IN ('D2-C1', 'd2-c1')) = 2,
    'PASS', 'FAIL'));

-- expect N01 | 1062 | uq_consumers_ref | duplicate consumer reference
INSERT INTO voltledger_test.consumers (consumer_ref, display_name) VALUES ('D2-C1', 'Duplicate');
-- expect N02 | 1062 | uq_accounts_login | duplicate login email
INSERT INTO voltledger_test.user_accounts (account_ref, login_email, credential_verifier)
    VALUES ('D2-N02', 'd2-admin@example.invalid', X'13');
-- expect N03 | 1062 | uq_meters_serial | duplicate meter serial
INSERT INTO voltledger_test.meters (serial_number, consumer_id) VALUES ('D2-M1', 1);
-- expect N04 | 1452 | fk_meters_consumer | missing referenced consumer
INSERT INTO voltledger_test.meters (serial_number, consumer_id) VALUES ('D2-N04', 999999);
-- expect N05 | 1364 | display_name | missing mandatory field
INSERT INTO voltledger_test.consumers (consumer_ref) VALUES ('D2-N05');
-- expect N06 | 3819 | ck_consumers_state | invalid operational state
INSERT INTO voltledger_test.consumers (consumer_ref, display_name, operational_state)
    VALUES ('D2-N06', 'Invalid state', 'DISABLED');
-- expect N07 | 3819 | ck_readings_nonnegative | negative cumulative reading
INSERT INTO voltledger_test.meter_readings (meter_id, slot_month, reading_kind, cumulative_kwh, recorded_at)
    VALUES (1, '2026-04-01', 'CLOSING', -0.001, '2026-04-30');
-- expect N08 | 1062 | uq_readings_slot | duplicate observation slot
INSERT INTO voltledger_test.meter_readings (meter_id, slot_month, reading_kind, cumulative_kwh, recorded_at)
    VALUES (1, '2026-01-01', 'CLOSING', 110.100, '2026-01-31');
-- expect N09 | 1062 | uq_readings_baseline | duplicate baseline in another slot
INSERT INTO voltledger_test.meter_readings (meter_id, slot_month, reading_kind, cumulative_kwh, recorded_at)
    VALUES (1, '2026-02-01', 'BASELINE', 101.100, '2026-02-01');
-- expect N10 | 3819 | ck_tariff_slabs_band | slab upper bound equals lower
INSERT INTO voltledger_test.tariff_slabs (tariff_version_id, slab_no, lower_kwh, upper_kwh, rate_inr_per_kwh)
    VALUES (2, 1, 100, 100, 1);
-- expect N11 | 3819 | ck_tariff_slabs_band | negative tariff rate
INSERT INTO voltledger_test.tariff_slabs (tariff_version_id, slab_no, lower_kwh, upper_kwh, rate_inr_per_kwh)
    VALUES (2, 2, 0, 100, -0.0001);
-- expect N12 | 1062 | uq_tariff_versions_published_month | duplicate published period
UPDATE voltledger_test.tariff_versions SET published_at = '2025-12-31 10:00:00' WHERE tariff_version_id = 3;
-- expect N13 | 1062 | uq_bills_meter_month | duplicate monthly bill
INSERT INTO voltledger_test.bills
    (bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id, tariff_version_id, due_date, posted_total_inr)
    VALUES ('D2-N13', 1, '2026-01-01', 3, 4, 1, '2026-02-16', 10.00);
-- expect N14 | 1062 | uq_bills_opening | duplicate opening reading
INSERT INTO voltledger_test.bills
    (bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id, tariff_version_id, due_date, posted_total_inr)
    VALUES ('D2-N14', 1, '2026-03-01', 1, 4, 1, '2026-04-16', 10.00);
-- expect N15 | 1062 | uq_bills_closing | duplicate closing reading
INSERT INTO voltledger_test.bills
    (bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id, tariff_version_id, due_date, posted_total_inr)
    VALUES ('D2-N15', 1, '2026-03-01', 3, 2, 1, '2026-04-16', 10.00);
-- expect N16 | 1062 | uq_bill_items_fixed | duplicate fixed line
INSERT INTO voltledger_test.bill_items (bill_id, line_no, slab_id, posted_line_inr) VALUES (1, 3, NULL, 10.00);
-- expect N17 | 1062 | uq_bill_items_slab | duplicate allocated energy slab
INSERT INTO voltledger_test.bill_items (bill_id, line_no, slab_id, posted_line_inr) VALUES (1, 3, 1, 10.00);
-- expect N18 | 3819 | ck_bills_month_total | negative bill amount
UPDATE voltledger_test.bills SET posted_total_inr = -0.01 WHERE bill_id = 1;
-- expect N19 | 3819 | ck_payments_positive | zero payment
UPDATE voltledger_test.payments SET posted_inr = 0 WHERE payment_id = 1;
-- expect N20 | 3819 | ck_payments_positive | negative payment
UPDATE voltledger_test.payments SET posted_inr = -0.01 WHERE payment_id = 1;
-- expect N21 | 1062 | uq_payments_ref | duplicate payment reference
UPDATE voltledger_test.payments SET payment_ref = 'D2-P1' WHERE payment_id = 2;
-- expect N22 | 1062 | uq_payments_receipt | duplicate receipt reference
UPDATE voltledger_test.payments SET receipt_ref = 'D2-RC1' WHERE payment_id = 2;
-- expect N23 | 1062 | uq_payments_actor_token | duplicate actor/token key
UPDATE voltledger_test.payments SET initiator_account_id = 1 WHERE payment_id = 2;
-- expect N24 | 3819 | ck_complaints_subject_path | no complaint subject path
INSERT INTO voltledger_test.complaints (complaint_ref, subject, description) VALUES ('D2-N24', 'Case', 'Description');
-- expect N25 | 3819 | ck_complaints_subject_path | multiple complaint subject paths
INSERT INTO voltledger_test.complaints (complaint_ref, general_consumer_id, context_bill_id, subject, description)
    VALUES ('D2-N25', 1, 1, 'Case', 'Description');
-- expect N26 | 1062 | PRIMARY | duplicate complaint event sequence
INSERT INTO voltledger_test.complaint_events (complaint_id, event_seq, actor_account_id, new_status, event_at)
    VALUES (1, 1, 1, 'OPEN', '2026-02-03 12:00:00');
-- expect N27 | 3819 | ck_complaint_events_state | invalid complaint status
INSERT INTO voltledger_test.complaint_events (complaint_id, event_seq, actor_account_id, new_status, event_at)
    VALUES (1, 4, 1, 'INVALID', '2026-02-03 12:00:00');
-- expect N28 | 1451 | fk_meters_consumer | referenced parent cannot be deleted
DELETE FROM voltledger_test.consumers WHERE consumer_id = 2;
-- expect N29 | 1062 | uq_accounts_consumer | duplicate account for one consumer
UPDATE voltledger_test.user_accounts SET consumer_id = 1 WHERE account_id = 3;
-- expect N30 | 1062 | uq_invites_redeemed_consumer | second redemption of one subject
UPDATE voltledger_test.enrollment_invitations SET revoked_at = NULL, redeemed_at = '2025-12-30 03:00:00'
    WHERE invitation_id = 2;
-- expect N31 | 3819 | ck_invites_outcome | redemption at the exclusive expiry boundary
UPDATE voltledger_test.enrollment_invitations SET redeemed_at = '2026-01-02 01:00:00' WHERE invitation_id = 1;
-- expect N32 | 3819 | ck_meters_service_dates | invalid retirement boundary
UPDATE voltledger_test.meters SET retired_on = '2026-01-01' WHERE meter_id = 1;
-- expect N33 | 3819 | ck_readings_slot | invalid reading kind
UPDATE voltledger_test.meter_readings SET reading_kind = 'closing' WHERE reading_id = 2;
-- expect N34 | 3819 | ck_tariff_versions_publish_ready | published tariff misses required fixed charge
UPDATE voltledger_test.tariff_versions SET published_at = '2025-12-31' WHERE tariff_version_id = 2;
-- expect N35 | 3819 | ck_bills_distinct_inputs | equal opening and closing observations
UPDATE voltledger_test.bills SET opening_reading_id = closing_reading_id WHERE bill_id = 1;
-- expect N36 | 3819 | ck_bill_items_amount | negative posted line amount
UPDATE voltledger_test.bill_items SET posted_line_inr = -0.01 WHERE bill_id = 1 AND line_no = 1;
-- expect N37 | 3819 | ck_complaint_events_note | resolution note lacks visibility
UPDATE voltledger_test.complaint_events SET note_visibility = NULL WHERE complaint_id = 1 AND event_seq = 3;
-- expect N38 | 1062 | uq_meters_predecessor | duplicate successor for one predecessor
INSERT INTO voltledger_test.meters (serial_number, consumer_id, commissioned_from, predecessor_meter_id)
    VALUES ('D2-N38', 1, '2026-04-01', 1);
-- expect N39 | 1452 | fk_meters_predecessor | missing self-referenced predecessor
INSERT INTO voltledger_test.meters (serial_number, consumer_id, commissioned_from, predecessor_meter_id)
    VALUES ('D2-N39', 1, '2026-04-01', 999999);
-- expect N40 | 1452 | fk_complaints_meter | complaint context FK validates existence
UPDATE voltledger_test.complaints SET context_meter_id = 999999 WHERE complaint_id = 3;
-- expect N41 | 3819 | ck_payments_token_nonempty | empty request token
UPDATE voltledger_test.payments SET request_token = X'' WHERE payment_id = 1;
-- expect N42 | 3819 | ck_accounts_state | invalid login state
UPDATE voltledger_test.user_accounts SET access_state = 'ACTIVE' WHERE account_id = 1;
-- expect N43 | 1062 | uq_invites_verifier | duplicate retained invitation verifier
UPDATE voltledger_test.enrollment_invitations SET token_verifier = UNHEX(SHA2('d2-fixture', 256)) WHERE invitation_id = 2;
-- expect N44 | 3819 | ck_complaints_text | empty complaint text
UPDATE voltledger_test.complaints SET subject = '   ' WHERE complaint_id = 1;
-- expect N45 | 3819 | ck_audit_events_descriptor_nonempty | blank historical descriptor
UPDATE voltledger_test.audit_events SET target_kind = '' WHERE audit_ref = 'D2-AUD1';
-- expect N46 | 3819 | ck_tariff_versions_draft_fields | invalid effective-month date shape
UPDATE voltledger_test.tariff_versions SET effective_month = '2026-01-02' WHERE tariff_version_id = 2;
-- expect N47 | 3819 | ck_consumers_identity | leading space on canonical consumer reference
UPDATE voltledger_test.consumers SET consumer_ref = ' D2-C1' WHERE consumer_id = 1;
-- expect N48 | 3819 | ck_accounts_identity | empty credential verifier
UPDATE voltledger_test.user_accounts SET credential_verifier = X'' WHERE account_id = 1;
-- expect N49 | 3819 | ck_readings_slot | invalid reading-month coordinate
UPDATE voltledger_test.meter_readings SET slot_month = '2026-01-02' WHERE reading_id = 2;
-- expect N50 | 1264 | rate_inr_per_kwh | strict decimal overflow
UPDATE voltledger_test.tariff_slabs SET rate_inr_per_kwh = 10000.0000 WHERE slab_id = 1;

-- expect P07 | 0 | unused consumer deletion preserves historical audit target
DELETE FROM voltledger_test.consumers WHERE consumer_id = 3;
SELECT CONCAT('D2:P07:', IF(
    ROW_COUNT() = 1 AND NOT EXISTS (SELECT 1 FROM voltledger_test.consumers WHERE consumer_id = 3)
    AND EXISTS (SELECT 1 FROM voltledger_test.audit_events WHERE target_kind = 'CONSUMER' AND target_ref = 'D2-C3'),
    'PASS', 'FAIL'));

-- expect P08 | 0 | rollback removes all temporary fixture rows
ROLLBACK;
SELECT CONCAT('D2:P08:', IF(
    NOT EXISTS (SELECT 1 FROM voltledger_test.consumers)
    AND NOT EXISTS (SELECT 1 FROM voltledger_test.audit_events), 'PASS', 'FAIL'));
