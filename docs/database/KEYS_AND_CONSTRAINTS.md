# Keys and proposed constraints

This register names the M4 declarative layer. All base relations have a NOT NULL primary key, many-to-one links use the [FK register](REFERENTIAL_ACTIONS.md), and optional participation uses the [mapping](RELATIONAL_MAPPING.md). Scoped uniqueness is distinguished from candidate keys over every tuple.

## Named keys

| Relation | Primary key | Ordinary alternate/unique indexes | Scoped expression uniqueness |
| --- | --- | --- | --- |
| consumers | consumer_id | uq_consumers_ref (consumer_ref) | — |
| user_accounts | account_id | uq_accounts_ref (account_ref), uq_accounts_login (login_email), uq_accounts_consumer (consumer_id, nullable) | — |
| enrollment_invitations | invitation_id | uq_invites_ref (invitation_ref), uq_invites_verifier (token_verifier, nullable) | uq_invites_redeemed_consumer applies to consumer_id only where redeemed_at is non-NULL |
| meters | meter_id | uq_meters_serial (serial_number), uq_meters_predecessor (predecessor_meter_id, nullable) | — |
| meter_readings | reading_id | uq_readings_slot (meter_id, slot_month, reading_kind) | uq_readings_baseline applies to meter_id only for BASELINE |
| tariff_versions | tariff_version_id | uq_tariff_versions_ref (version_ref) | uq_tariff_versions_published_month applies to effective_month only where published_at is non-NULL |
| tariff_slabs | slab_id | uq_tariff_slabs_ordinal (tariff_version_id, slab_no) | Published lower-bound uniqueness comes from validated ordered bands |
| bills | bill_id | uq_bills_ref (bill_ref), uq_bills_meter_month (meter_id, billing_month), uq_bills_opening (opening_reading_id), uq_bills_closing (closing_reading_id) | — |
| bill_items | (bill_id, line_no) | uq_bill_items_slab (bill_id, slab_id, nullable slab component) | uq_bill_items_fixed applies to bill_id only where slab_id is NULL |
| payments | payment_id | uq_payments_ref (payment_ref), uq_payments_receipt (receipt_ref), uq_payments_actor_token (initiator_account_id, request_token) | — |
| complaints | complaint_id | uq_complaints_ref (complaint_ref) | — |
| complaint_events | (complaint_id, event_seq) | — | — |
| audit_events | audit_id | uq_audit_events_ref (audit_ref) | — |

In each expression index, use the stated key in scope and NULL otherwise. The expression is virtual, not a stored business attribute or an FK target. Ordinary UNIQUE permits multiple NULLs. That property intentionally permits many admin accounts, unredeemable verifiers, nonreplacement meters, and ENERGY lines outside the fixed-line discriminator. It would be wrong to rely on a nullable reading date to enforce one baseline. This design requires slot_month on all readings and separately enforces the baseline guard. [MySQL 8.4 unique and functional indexing](https://dev.mysql.com/doc/refman/8.4/en/create-index.html).

## Row domains

All checks below are proposals for single-row conditions. Meter predecessor self-comparison is deferred to the write guard because MySQL disallows CHECK references to an AUTO_INCREMENT column. FKs that overlap row checks use default restrictive action without a mutating cascade or SET NULL. For optional expressions, write explicit IS NULL/IS NOT NULL predicates in the active branches so UNKNOWN cannot admit malformed combinations. See [MySQL 8.4 CHECK constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html) and [MySQL's CHECK/FK design notes](https://dev.mysql.com/worklog/task/?id=929).

| Relation | Proposed named row checks |
| --- | --- |
| consumers | ck_consumers_state enumerates ACTIVE/DEACTIVATED. Reference and display name must be trimmed nonempty. |
| user_accounts | ck_accounts_state enumerates ENABLED/DISABLED. Canonical login/reference and nonempty verifier checked at boundary. NULL consumer is a structural administrator role; protect the creation path. |
| enrollment_invitations | ck_invites_outcome requires at most one terminal time, neither before issue, any redemption strictly before issue +24h. Verifier length obtained by digest contract. Live-branch requirement and cleanup are time-aware operational guards. |
| meters | ck_meters_service_dates permits draft with no commissioned/retired dates, non-draft month-start commissioning and optional later month-start retirement. A predecessor requires commissioning; exact old/new boundary and nonself/cycle validation happen in transaction. |
| meter_readings | ck_readings_slot: literal kind in BASELINE/CLOSING and month-start slot; ck_readings_nonnegative. Authoritative payload rejects excessive scale before database conversion. |
| tariff_versions | ck_tariff_versions_draft_fields: optional proposed month is first day and fixed charge if present ≥0. ck_tariff_versions_publish_ready requires both present for published row. |
| tariff_slabs | ck_tariff_slabs_band: ordinal positive, lower/rate nonnegative, finite exclusive upper strictly above lower. Sort/continuity and sole final open band checked at publication. |
| bills | ck_bills_distinct_inputs, ck_bills_month_total: opening differs from closing, month starts on day 1 and total ≥0. Verify calendar date limits and the actual issued date at issuance. |
| bill_items | ck_bill_items_amount: line_no positive and line amount ≥0. NULL slab denotes FIXED; a present slab denotes ENERGY and requires positive reconstructed allocation on the issue path. |
| payments | ck_payments_positive and ck_payments_token_nonempty. All canonical key parts are NN. Validate token length and scale before conversion. |
| complaints | ck_complaints_subject_path counts non-NULL subject anchors and requires exactly 1. General case uses the general consumer anchor; each contextual branch supplies the owner through its FK path. |
| complaint_events | ck_complaint_events_state: seq=1 requires OPEN; seq>1 permits only IN_PROGRESS/RESOLVED/CLOSED. ck_complaint_events_note: paired note/visibility, nonblank if noted and CONSUMER for required resolution note. Reopen reason and previous-state edge checked within write transaction. |
| audit_events | ck_audit_events_descriptor_nonempty and service allowlists for action/target. Bounds and redaction for narratives. |

Conditional uniqueness ensures **at most one** baseline/fixed line, not existence. Creation/commissioning and issuance own the minimum-child checks. Simple FKs validate target existence at write time. They do not validate date roles, computed tariff continuity, actor authority, same-version pricing or bill ownership. The [enforcement matrix](CONSTRAINT_ENFORCEMENT_MATRIX.md) places each of those checks.

## Financial capacity

Maximum cumulative or derived bill usage is 999,999,999.999 kWh from DECIMAL(12,3); max rate is 9,999.9999 using DECIMAL(8,4). Their product fits DECIMAL(20,7), whose integer capacity is 13 digits. For the total, positive allocations each consume at least 0.001 kWh, giving a theoretical upper bound of 999,999,999,999 positive lines under the approved quantization. Total raw charge is at most max consumption × max rate. Add at most ₹0.005 rounding per positive line and ₹9,999,999,999.99 fixed charge. This bounds total below ₹10,015,000,000,000, comfortably within DECIMAL(16,2) maximum ₹99,999,999,999,999.99. BIGINT ordinals cover the line bound including the fixed line. No claim is made about practical workloads near the theoretical maximum.

Use exact decimal input parsing and widened exact arithmetic for intermediate sums. Prevalidate excess precision before conversion, guard aggregate/storage ranges, and round only posted lines half-up per M1. Report sums across many bills may need a wider result than a single bill. Payment posting compares exact paise outstanding before writing. [MySQL 8.4 decimal types](https://dev.mysql.com/doc/refman/8.4/en/fixed-point-types.html), [exact rounding](https://dev.mysql.com/doc/refman/8.4/en/precision-math-rounding.html).
