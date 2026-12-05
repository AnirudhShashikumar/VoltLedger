# Functional dependencies and per-relation proof

FDs are based on intended business states and keys. A candidate key is minimal and total. **K → rest** means that the key determines every other stored attribute. Prime attributes are the union of the unconditional candidate keys. Analyze conditional uniqueness on its active branch rather than treating SQL NULL as a known value. Audit summaries are single redacted text values and contain no repeating database facts.

## Stored attribute sets and determinants

In each row **non-prime attributes are exactly the other attributes in the displayed set**. The basis excludes trivial and inferred dependencies. Query-only projections are outside the base relations.

| Relation | Complete stored attribute set | Meaningful FD basis and candidate keys | Prime attributes |
| --- | --- | --- | --- |
| consumers | consumer_id, consumer_ref, display_name, contact_phone, operational_state | consumer_id → rest; consumer_ref → rest. | consumer_id, consumer_ref |
| user_accounts | account_id, account_ref, login_email, credential_verifier, consumer_id, access_state | account_id → rest; account_ref → rest; login_email → rest. Enrolled rows: consumer_id → rest. Role is inferred. | account_id, account_ref, login_email |
| enrollment_invitations | invitation_id, invitation_ref, consumer_id, issuer_account_id, intended_login_email, token_verifier, issued_at, revoked_at, redeemed_at | invitation_id → rest; invitation_ref → rest. Retained verifier rows: token_verifier → rest. Redeemed rows: consumer_id → rest. Result and expiry derive. | invitation_id, invitation_ref |
| meters | meter_id, serial_number, consumer_id, predecessor_meter_id, commissioned_from, retired_on | meter_id → rest; serial_number → rest. Replacement branch: predecessor_meter_id → rest. | meter_id, serial_number |
| meter_readings | reading_id, meter_id, slot_month, reading_kind, cumulative_kwh, recorded_at | reading_id → rest; (meter_id,slot_month,reading_kind) → rest. Baseline branch: meter_id → rest. Canonical capture date is excluded because (slot_month,reading_kind) would determine it. | reading_id, meter_id, slot_month, reading_kind |
| tariff_versions | tariff_version_id, version_ref, version_name, effective_month, configured_fixed_inr, published_at | tariff_version_id → rest; version_ref → rest. Effective month is a key of published rows only. | tariff_version_id, version_ref |
| tariff_slabs | slab_id, tariff_version_id, slab_no, lower_kwh, upper_kwh, rate_inr_per_kwh | slab_id → rest; (tariff_version_id,slab_no) → rest. In published bands (version, lower) is identifying; (version, upper) is identifying for finite published bands. | slab_id, tariff_version_id, slab_no |
| bills | bill_id, bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id, tariff_version_id, due_date, posted_total_inr | bill_id → rest; bill_ref → rest; (meter_id,billing_month) → rest; opening_reading_id → rest; closing_reading_id → rest. Each role is independently NN unique. | bill_id, bill_ref, meter_id, billing_month, opening_reading_id, closing_reading_id |
| bill_items | bill_id, line_no, slab_id, posted_line_inr | (bill_id,line_no) → rest. ENERGY branch: (bill_id,slab_id) → rest. FIXED branch: bill_id → rest. Slab alone does not determine amount. Allocated units are available only from the pinned input/slab projection; if persisted alongside posted amount, (slab_id, allocated_kwh) would determine it among energy rows. | bill_id, line_no |
| payments | payment_id, payment_ref, receipt_ref, bill_id, initiator_account_id, request_token, posted_inr, posted_at | payment_id → rest; payment_ref → rest; receipt_ref → rest; (initiator_account_id,request_token) → rest. | payment_id, payment_ref, receipt_ref, initiator_account_id, request_token |
| complaints | complaint_id, complaint_ref, general_consumer_id, context_bill_id, context_meter_id, subject, description | complaint_id → rest; complaint_ref → rest. Three exclusive subject paths; each anchor can recur across cases. | complaint_id, complaint_ref |
| complaint_events | complaint_id, event_seq, actor_account_id, new_status, event_at, event_note, note_visibility | (complaint_id,event_seq) → rest. Status alone does not determine actor, instant or note. Previous status derives via preceding event. | complaint_id, event_seq |
| audit_events | audit_id, audit_ref, actor_account_id, action_code, occurred_at, target_kind, target_ref, reason, safe_change_summary | audit_id → rest; audit_ref → rest. Actor, target and time can recur. | audit_id, audit_ref |

## Normalization assessment

| Relation | 1NF | 2NF across all keys | 3NF and highest form under stated FD basis | Remaining integrity |
| --- | --- | --- | --- | --- |
| consumers | Scalar profile fields | Single-attribute keys | Key determinants only; BCNF | Authorized transitions and eligible deletion. |
| user_accounts | Single login and verifier per row | Single-attribute keys including scoped one | Derive role; no copied profile attributes; BCNF | Secure bootstrap, enrollment and revocation. |
| enrollment_invitations | One grant per row, scalar facts | Single-attribute keys | No copied result account/owner or deterministic expiry; BCNF | One live grant, redemption timing and scope. |
| meters | Scalar serial and service dates | Single-attribute keys | No copied owner data or service state; BCNF | Acyclic same-owner replacement and service span. |
| meter_readings | Kind/month are atomic | No proper subset of contextual key yields actual value or entry time for all observations | Derived capture date avoids non-key determinant; BCNF | Commissioning baseline existence, chronology and pinning. |
| tariff_versions | Scalar version facts | Single-attribute keys | No copied end/state; BCNF | Append-only schedule and verified complete bands. |
| tariff_slabs | Scalar bounds and rate | Ordinal repeats across versions, version has many distinct slabs | Version dates/fixed charge live in version; BCNF | Contiguity and sole open final band. |
| bills | One issued tuple, independent input roles | Meter or month alone determine neither bill due date nor amount | Ownership not duplicated; due stored, issue derived; BCNF | Same-meter, period and tariff checks, totals reconciliation. |
| bill_items | One line per tuple | Bill alone does not determine all line charges; line number repeats | Kind and units derive; version and rate are not cloned; all listed stored determinants are keys or scoped keys on their active subtypes; BCNF | Exactly one fixed; correct applied tariff band and line totals. |
| payments | One successful event per row | Actor and token alone do not determine payload globally | No mutable status, copied balance or constant method column; BCNF | Posting concurrency and replay conflict. |
| complaints | Three atomic optional path columns | Single-attribute keys | No copied consumer owner or stored current status; BCNF | Exclusive path and supplied-subject authority. |
| complaint_events | One event and scalar note | Neither complaint nor sequence alone determines event details | Prior status from earlier event; BCNF | Initial OPEN, contiguous append, role/edge conditions. |
| audit_events | Scalar descriptor and one redacted narrative | Single-attribute keys | No copied account details or polymorphic target FK; BCNF | Append-only, attribution and redaction. |

Scoped facts are not evidence that a nullable column is a total key. Fixed lines have bill_id as a key only within that branch. Published schedule keys apply only to published facts; drafts can repeat effective starts or lower bounds. On bill-linked or meter-linked complaints, the owner is a consequence of the resolved target and is not copied. The stored issued total is determined by bill identity locally and reconciled with line summation across relations. This aggregate constraint does not introduce a non-key determinant in bills. The 3NF and BCNF conclusions are logical and conditional on this FD basis; other operational invariants require later execution.
