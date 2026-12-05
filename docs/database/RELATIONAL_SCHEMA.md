# VoltLedger logical relational schema

M3 maps all 13 accepted conceptual types to **13 base relations**. The 22 conceptual relationships map to **21 proposed foreign keys** and derived paths, with no junction relation. Session implementation stays in M7. This is the implementation baseline for M4 subject to approval. MySQL types and database mechanisms below are proposals.

Use the [data dictionary](DATA_DICTIONARY.md) for the complete attribute set, [mapping](RELATIONAL_MAPPING.md) for conceptual roles, [keys](KEYS_AND_CONSTRAINTS.md) for uniqueness and row domains, and [referential actions](REFERENTIAL_ACTIONS.md) for FK definitions. The [normalization proof](FUNCTIONAL_DEPENDENCIES.md) and [enforcement matrix](CONSTRAINT_ENFORCEMENT_MATRIX.md) document the distinction between local keys and transaction-level consistency.

## Relations and identifiers

AK lists unconditional alternate keys. Scoped unique keys apply only in the stated branch. An unconditional key always identifies exactly one relation tuple.

| Relation | Primary key | AK | Additional scoped uniqueness | Purpose |
| --- | --- | --- | --- | --- |
| consumers | consumer_id | consumer_ref | — | Operational profile; may exist before enrollment. |
| user_accounts | account_id | account_ref; login_email | consumer_id when present | Credentials and retained actor identity. |
| enrollment_invitations | invitation_id | invitation_ref | token_verifier when present; one redeemed invitation per consumer | Historical grants and successful use. |
| meters | meter_id | serial_number | predecessor_meter_id when present | Lifelong ownership and service history. |
| meter_readings | reading_id | (meter_id, slot_month, reading_kind) | One BASELINE per meter across all months | Exact cumulative observed slot value. |
| tariff_versions | tariff_version_id | version_ref | effective_month for published versions | Draft and immutable published schedules. |
| tariff_slabs | slab_id | (tariff_version_id, slab_no) | (version, lower bound) for published schedules, enforced at publication | Ordered exact rate band. |
| bills | bill_id | bill_ref; (meter_id, billing_month); opening_reading_id; closing_reading_id | — | Issued financial obligation and exact historical lineage. |
| bill_items | (bill_id, line_no) | — | (bill_id, slab_id) for energy; one fixed line per bill | Immutable posted line amount; units derive from pinned inputs. |
| payments | payment_id | payment_ref; receipt_ref; (initiator_account_id, request_token) | — | Immutable successful simulated posting. |
| complaints | complaint_id | complaint_ref | One subject path per row | Service case and exclusive optional context. |
| complaint_events | (complaint_id, event_seq) | — | — | Immutable, ordered complaint history and actor. |
| audit_events | audit_id | audit_ref | — | Durable actor and historical target evidence. |

Use unsigned BIGINT internal identities for strong types and for the two weak types referenced from other relations. Simple surrogate references keep the bill and line relationships small while mandatory alternate keys preserve reading slot and slab identity. Bill items and complaint events use their owner plus sequence directly. Keep identifiers exact across any JavaScript boundary by passing safe string representations.

## Stored and derived facts

- Store a bill's assigned **due_date**, amount, period, meter, both inputs and exact tariff version. Reconstruct issue_date from the immutable due date minus the fixed M1 rule of 15 calendar days. The issuance operation verifies the local issue date and records it in safe audit evidence. A future rule change requires an explicit historical policy version or migration that preserves original issue dates.
- A reading's canonical capture date derives from slot and kind. Verify the supplied actual measured date before accepting the slot. Store the entry instant separately. Deriving the canonical date never legitimizes an estimate or a backdated claim.
- Slab reference supplies the applied version's exact historical rate. A NULL slab denotes FIXED; a non-NULL slab denotes ENERGY. Derive that energy band's allocated kWh from the pinned readings and the linked immutable slab bounds. Store each line's rounded amount and the bill's exact posted total. Keeping units as well would create a slab/units determinant for the posted amount under the fixed M1 rule. Total is a cross-relation reconciliation fact.
- Complaints have exactly one subject path. General case uses general_consumer_id; a meter case derives owner from its meter; a bill case derives owner from its bill's meter. Validate any supplied subject against that path before insert. Retain stable paths for historic records.
- Account role derives from presence of consumer_id. Only the authorized administrative bootstrap path can create a NULL consumer link. Invitation result derives from the redeemed invitation's consumer and that consumer's unique enrolled account. Password and token handling remain in M7.
- Derive tariff validity end, payment method (constant SIMULATED in this release), currency (INR), previous complaint status and current status, overdue classification, paid totals, balances, and receipt presentation. Complaint events store the new state, note and ordering independently of client clocks.

### Normalization boundary

A relation can be 3NF even if its values must reconcile with another relation. Amount totals, publication chronology, ownership, pending invitations and minimum child counts require guarantees beyond local FDs. Evaluation and case evidence are in the [worked analysis](NORMALIZATION_ANALYSIS.md) and [logical validation](RELATIONAL_MODEL_VALIDATION.md).
