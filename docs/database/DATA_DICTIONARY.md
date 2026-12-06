# VoltLedger data dictionary

These 88 column definitions match the executed MySQL 8.4.13 schema in both D2 targets. **NN** is required, **N** is nullable with a `DEFAULT NULL`, and **—** means no supplied default. **I** means internal, **P** personal, **F** financial and **S** security-restricted. Examples are synthetic. ID means `BIGINT UNSIGNED`. The 11 single-column surrogate PKs use `AUTO_INCREMENT`. B means `utf8mb4_0900_bin` on `VARCHAR`. Other text inherits `utf8mb4_0900_ai_ci`. The write boundary validates canonical identifiers, including surrounding whitespace and controls. UTC means the caller supplies `DATETIME(6)` values in UTC.

The two non-NULL business defaults are `consumers.operational_state = 'ACTIVE'` and `user_accounts.access_state = 'ENABLED'`. Both were observed in metadata and exercised by omitting the columns on insert. The key register and verification report identify the 21 CHECKs and eight scoped unique indexes. Functional index parts are internal to MySQL and do not add visible columns. [Keys and constraints](KEYS_AND_CONSTRAINTS.md) · [Physical verification](PHYSICAL_SCHEMA_VERIFICATION.md)

## consumers

Operational profiles. BR-AUTH-01, BR-METER-01, BR-COMPLAINT-01, BR-RETENTION-01.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| consumer_id | ID | NN/generated | PK | Stable internal identity | I / 101 |
| consumer_ref | VARCHAR(32) B | NN/— | AK | Immutable nonempty reference | P / CV-101 |
| display_name | VARCHAR(120) | NN/— | — | Trimmed nonempty; authorized update | P / Riya Rao |
| contact_phone | VARCHAR(25) | N/NULL | — | Optional authorized contact field | P / 0000000101 |
| operational_state | VARCHAR(11) B | NN/ACTIVE | — | ACTIVE or DEACTIVATED; guarded transition | I / ACTIVE |

## user_accounts

Credentials and enduring actor identities. BR-AUTH-01, BR-PAYMENT-02, BR-COMPLAINT-02, BR-RETENTION-01.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| account_id | ID | NN/generated | PK | Stable actor | I / 10 |
| account_ref | VARCHAR(32) B | NN/— | AK | Immutable canonical reference | I / AC-010 |
| login_email | VARCHAR(254) B | NN/— | AK | Canonical normalized login, immutable in first release | P / admin@example.invalid |
| credential_verifier | VARBINARY(255) | NN/— | — | Nonempty salted encoded verifier; rotate on password change | S / withheld synthetic verifier |
| consumer_id | ID | N/NULL | FK F01, scoped UQ | Profile link, immutable. NULL only under authorized admin bootstrap | P / NULL |
| access_state | VARCHAR(8) B | NN/ENABLED | — | ENABLED or DISABLED; retains identity | S / ENABLED |

## enrollment_invitations

Grant and historical outcome. BR-AUTH-01, BR-RETENTION-01, CC-01–CC-02.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| invitation_id | ID | NN/generated | PK | Stable invitation identity | I / 20 |
| invitation_ref | VARCHAR(32) B | NN/— | AK | Immutable grant reference | I / INV-020 |
| consumer_id | ID | NN/— | FK F02, scoped redeemed key | Original immutable subject | P / 101 |
| issuer_account_id | ID | NN/— | FK F03 | Issuing admin retained for attribution | I / 10 |
| intended_login_email | VARCHAR(254) B | NN/— | — | Canonical invited login snapshot, immutable | P / member@example.invalid |
| token_verifier | BINARY(32) | N/NULL | scoped UQ | Sized digest/keyed verifier; required on issue and eligible for later cleanup | S / withheld synthetic digest |
| issued_at | DATETIME(6) UTC | NN/— | — | Immutable, expiry derives at +24h | I / 2026-01-05 10:00:00.000000 |
| revoked_at | DATETIME(6) UTC | N/NULL | — | Terminal if set, at or after issuance | I / NULL |
| redeemed_at | DATETIME(6) UTC | N/NULL | — | Terminal, prior to expiry, atomic with account | I / 2026-01-05 11:00:00.000000 |

## meters

Service and ownership. BR-METER-01, BR-METER-02, BR-RETENTION-01.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| meter_id | ID | NN/generated | PK | Stable asset identity | I / 201 |
| serial_number | VARCHAR(64) B | NN/— | AK | Immutable serial reserved while retained | I / MTR-A1 |
| consumer_id | ID | NN/— | FK F04 | Immutable lifetime owner including draft | P / 101 |
| predecessor_meter_id | ID | N/NULL | FK F05, scoped UQ | Optional prior asset; one successor per predecessor | I / NULL |
| commissioned_from | DATE | N/NULL | — | Local first-day boundary set once on activation | I / 2026-01-01 |
| retired_on | DATE | N/NULL | — | First inactive local date, later month start, set once | I / NULL |

## meter_readings

Observed cumulative values. BR-READING-01, BR-READING-02, BR-BILL-01, BR-CALENDAR-01.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| reading_id | ID | NN/generated | PK | Stable identity for either input role | I / 302 |
| meter_id | ID | NN/— | FK F06, composite AK | Owning meter; immutable | I / 201 |
| slot_month | DATE | NN/— | composite AK | Month-start encoding, immutable | I / 2026-01-01 |
| reading_kind | VARCHAR(8) B | NN/— | composite AK, scoped baseline rule | BASELINE or CLOSING; derives capture date from slot | I / CLOSING |
| cumulative_kwh | DECIMAL(12,3) | NN/— | — | Nonnegative, corrections only within chronological bounds and while unpinned | I / 1600.000 |
| recorded_at | DATETIME(6) UTC | NN/— | — | Original acceptance instant, fixed after correction | I / 2026-02-02 09:15:00.000000 |

## tariff_versions

Shared tariff schedule. BR-TARIFF-01, BR-TARIFF-02.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| tariff_version_id | ID | NN/generated | PK | Stable version identity | I / 401 |
| version_ref | VARCHAR(32) B | NN/— | AK | Immutable draft/published reference | I / TV-001 |
| version_name | VARCHAR(120) | NN/— | — | Trimmed nonempty, editable in draft | I / Academic V1 |
| effective_month | DATE | N/NULL | scoped published UQ | First day, required at publication, then immutable | I / 2026-01-01 |
| configured_fixed_inr | DECIMAL(12,2) | N/NULL | — | Nonnegative, required at publication, then immutable | F / 100.00 |
| published_at | DATETIME(6) UTC | N/NULL | — | NULL signifies draft; set once to publish | I / 2025-12-15 10:00:00.000000 |

## tariff_slabs

Ordered bands. BR-TARIFF-01, BR-TARIFF-02, BR-BILL-02.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| slab_id | ID | NN/generated | PK | Stable band target for posted items | I / 410 |
| tariff_version_id | ID | NN/— | FK F07, composite AK | Owning version | I / 401 |
| slab_no | BIGINT UNSIGNED | NN/— | composite AK | Positive ordinal, frozen at publication | I / 1 |
| lower_kwh | DECIMAL(12,3) | NN/— | Publication rule (guarded) | Inclusive nonnegative bound. The publication operation verifies distinct, contiguous lower bounds within the version. | I / 0.000 |
| upper_kwh | DECIMAL(12,3) | N/NULL | — | Exclusive bound greater than lower; NULL is open end | I / 100.000 |
| rate_inr_per_kwh | DECIMAL(8,4) | NN/— | — | Exact nonnegative rate frozen on publication | F / 3.0000 |

## bills

Issued immutable obligations. BR-BILL-01–BR-BILL-03, BR-CALENDAR-01.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| bill_id | ID | NN/generated | PK | Issued record identity | I / 501 |
| bill_ref | VARCHAR(32) B | NN/— | AK | Immutable bill number | F / B-501 |
| meter_id | ID | NN/— | FK F08, composite AK | Billed meter and owner of both inputs | I / 201 |
| billing_month | DATE | NN/— | composite AK | Completed local month, encoded by first day | I / 2026-01-01 |
| opening_reading_id | ID | NN/— | FK F09, AK | Unique in opening role, pins exact observation | I / 301 |
| closing_reading_id | ID | NN/— | FK F10, AK | Unique in closing role, distinct from opening | I / 302 |
| tariff_version_id | ID | NN/— | FK F11 | Exact applied published version | I / 401 |
| due_date | DATE | NN/— | — | Assigned immutable due date; issue date derives at −15 local days | F / 2026-02-17 |
| posted_total_inr | DECIMAL(16,2) | NN/— | — | Nonnegative, reconciled to posted lines | F / 1825.00 |

## bill_items

Immutable posted lines. BR-BILL-02, BR-BILL-03, CC-14–CC-15.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| bill_id | ID | NN/— | PK component, FK F12, scoped UQs | Owning bill | I / 501 |
| line_no | BIGINT UNSIGNED | NN/— | PK component | Positive within bill | I / 1 |
| slab_id | ID | N/NULL | FK F13, scoped (bill,slab) UQ | Present on energy lines; NULL on fixed | I / 410 |
| posted_line_inr | DECIMAL(16,2) | NN/— | — | Nonnegative authoritative rounded line charge | F / 300.00 |

## payments

Successful simulated postings only. BR-PAYMENT-01, BR-PAYMENT-02.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| payment_id | ID | NN/generated | PK | Successful posting identity | I / 601 |
| payment_ref | VARCHAR(32) B | NN/— | AK | Immutable canonical payment reference | F / PAY-601 |
| receipt_ref | VARCHAR(32) B | NN/— | AK | Immutable original receipt | F / RCPT-601 |
| bill_id | ID | NN/— | FK F14 | Bill receiving funds | I / 501 |
| initiator_account_id | ID | NN/— | FK F15, composite AK | Retained authorized payer | I / 10 |
| request_token | VARBINARY(128) | NN/— | composite AK | Nonempty opaque correlation bytes, exact compare, excluded from audit output | S / retry-601-demo |
| posted_inr | DECIMAL(16,2) | NN/— | — | Positive exact immutable amount | F / 500.00 |
| posted_at | DATETIME(6) UTC | NN/— | — | Posting instant; local paid date derives | F / 2026-02-05 08:30:00.000000 |

## complaints

Service cases. BR-COMPLAINT-01, BR-COMPLAINT-02.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| complaint_id | ID | NN/generated | PK | Stable case identity | I / 701 |
| complaint_ref | VARCHAR(32) B | NN/— | AK | Immutable case reference | P / CMP-701 |
| general_consumer_id | ID | N/NULL | FK F16 | Direct subject only for a general case | P / NULL |
| context_bill_id | ID | N/NULL | FK F17 | Bill and hence owner when active path | F / 501 |
| context_meter_id | ID | N/NULL | FK F18 | Meter context and owner when active path | I / NULL |
| subject | VARCHAR(120) | NN/— | — | Nonempty submitted subject | P / Bill explanation |
| description | VARCHAR(1000) | NN/— | — | Nonempty submitted text, historical content | P / Please explain January charges. |

## complaint_events

Ordered immutable event history. BR-COMPLAINT-01, BR-COMPLAINT-02.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| complaint_id | ID | NN/— | PK component, FK F19 | Event owner | I / 701 |
| event_seq | BIGINT UNSIGNED | NN/— | PK component | Positive, contiguous from 1 in one complaint | I / 1 |
| actor_account_id | ID | NN/— | FK F20 | Retained acting account | I / 10 |
| new_status | VARCHAR(11) B | NN/— | — | OPEN, IN_PROGRESS, RESOLVED or CLOSED | I / OPEN |
| event_at | DATETIME(6) UTC | NN/— | — | Event instant, order by sequence | I / 2026-02-05 10:00:00.000000 |
| event_note | VARCHAR(1000) | N/NULL | — | Nonblank if present; required for resolution/reopen | P / NULL |
| note_visibility | VARCHAR(8) B | N/NULL | — | CONSUMER or INTERNAL when note exists; resolution CONSUMER | P / NULL |

## audit_events

Durable actor attribution. BR-RETENTION-01, BR-READING-02, NFR-AUDIT-01, CC-22.

| Column | MySQL type | Null/default | Key | Meaning and lifecycle | Class / example |
| --- | --- | --- | --- | --- | --- |
| audit_id | ID | NN/generated | PK | Independent event identity | I / 801 |
| audit_ref | VARCHAR(32) B | NN/— | AK | Immutable evidence reference | I / AUD-801 |
| actor_account_id | ID | NN/— | FK F21 | Retained actor | I / 10 |
| action_code | VARCHAR(32) B | NN/— | — | Allowlisted business action | I / DELETE_UNUSED_CONSUMER |
| occurred_at | DATETIME(6) UTC | NN/— | — | Committed event instant | I / 2026-02-05 11:00:00.000000 |
| target_kind | VARCHAR(24) B | NN/— | — | Allowlisted descriptor type, no target FK | I / CONSUMER |
| target_ref | VARCHAR(160) B | NN/— | — | Historical business reference or bounded contextual representation | P / CV-103 |
| reason | VARCHAR(1000) | N/NULL | — | Safe reason where required by action | I / Unused training profile |
| safe_change_summary | VARCHAR(1000) | N/NULL | — | One bounded redacted narrative with approved fields only | S / Removed unused profile |

The model exposes derived role, expires_at, capture_date, issue_date, charge_kind, allocated_kwh, method and previous_status under the M1 rules. Derivations are outside the base attribute sets.
