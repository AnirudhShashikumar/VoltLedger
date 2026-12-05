# VoltLedger conceptual data model

**Milestone M2** for Electricity Bill Management System, topic 21, 1BCS303.

This model translates the approved [M1 requirements](../planning/SOFTWARE_REQUIREMENTS_SPECIFICATION.md) into business entities, relationships and lifecycle constraints. It is the conceptual baseline for M3. It specifies business identity and meaning without selecting physical columns, storage types or enforcement mechanisms.

## Authority and reading order

1. The [entity catalogue](ENTITY_CATALOGUE.md) defines the 13 entities and their identifiers.
2. The [relationship catalogue](RELATIONSHIP_CATALOGUE.md) defines 22 binary relationships, including a recursive meter replacement. The [constraint catalogue](CONCEPTUAL_CONSTRAINTS.md) specifies the cross-relationship, value and lifecycle rules.
3. The [complete Chen sheet](diagrams/voltledger-chen-complete.svg) shows all relationships and attributes in coordinated panels. A repeated entity name across panels denotes the same entity type.
4. [Requirements traceability](ENTITY_REQUIREMENTS_TRACEABILITY.md) maps the approved contract to the model. [Conceptual validation](CONCEPTUAL_MODEL_VALIDATION.md) records the reviewed business scenarios.

## Candidate evaluation

| M2 candidate | Decision | Reason and disposition |
| --- | --- | --- |
| USER_ACCOUNT | Supporting security entity, strong | Stable actor and role identity supports sign-in, invitation redemption, revocation and attribution after access is disabled. |
| CONSUMER | Core, strong | A profile may exist before enrollment, owns meters and holds complaint scope. |
| METER | Core, strong | Unique manufacturer serial as used by the project anchors readings, ownership, service and replacements. |
| METER_READING | Core, weak | A baseline or closing is identified by its meter and contextual slot. Both categories share identity structure and capture semantics. Use a kind discriminator and rules, without separate subtypes. |
| TARIFF | Core as TARIFF_VERSION, strong | A version has identity while draft names and effective months are editable. The single shared schedule is the ordered set of published versions. |
| TARIFF_SLAB | Core, weak | The band has an ordinal only within a version. Version plus ordinal identifies it, independently of whether draft bounds are valid. |
| BILL | Core, strong | An issued consumer-facing reference is independent of meter identity. Meter and month jointly give an alternate identifier. |
| BILL_ITEM | Core, weak | A posted bill line is identified within the bill. Preserve the quantity and exact posted line amount, with a slab reference for an energy line. |
| PAYMENT | Core, strong | A successful payment reference uniquely identifies the immutable event. Receipt reference and actor/token are alternative identifiers of the same posting. |
| COMPLAINT | Core, strong | An independently referenced consumer support case can be general, bill-related or meter-related. |
| COMPLAINT_HISTORY | Core as COMPLAINT_EVENT, weak | Each event is identified by its position in one complaint's event sequence, with an initial OPEN event and immutable transitions. The history is the ordered event set. |
| AUDIT_LOG | Core as AUDIT_EVENT, strong | Keep durable business-event provenance and historical target descriptions. Runtime diagnostics, request logs and rejected unauthenticated requests stay technical. |
| ENROLLMENT_INVITATION | Supporting security entity, strong | Issuance, revocation, expiry/reissue and one-time redemption require a persistent lifecycle and evidence independently of eventual enrollment. |
| SESSION | Deferred to M7 technical design | Session persistence, expiry and revocation mechanisms are required by M1. They have no independent business identity in the core model. |

The 13 included types comprise 11 business types and 2 supporting security types. Four are weak because their keys require an owner identifier. The other nine have independent identifiers. A total participation constraint by itself gives no reason to call an entity weak. The conceptual count does not prescribe the eventual number of tables.

## Core modelling decisions

- **Consumer and operational owner.** A consumer may exist with no account and no meters. An individual persisted draft meter already belongs to one consumer, and the owner remains attached throughout the meter lifecycle. Draft meters await a baseline. Commissioned and retired meters retain exactly one. A replacement is a separate meter and identity, linked to the predecessor. Account disablement concerns authorization and is independent of operational eligibility for deactivation.
- **Reading roles.** Every issued bill has one opening and one closing reading. A baseline can open the first eligible month and cannot close one. A closing can close its own month once and open the immediately following month once, for the same meter. Both roles pin the reading. Catalogue bounds describe each role independently; chronology, category and same-meter equality require cross-relationship constraints.
- **Tariff and bill history.** An issued bill links its exact published tariff version and both measured inputs. For an energy line, the referenced immutable slab supplies the rate and bounds. The bill item preserves the delivered units and exact posted amount. This avoids copying stable slab definitions onto every bill line. The fixed line has no slab link and preserves the charged amount independent of current tariff. Bill amounts and due dates do not change when a later version activates.
- **Payments.** A bill may have no receipts or many payments. Only successful postings exist as PAYMENT, and each has one original receipt reference. Receipt contents are a projection over that payment and its bill. Actor and token identify a committed attempt under the same authority across bills. A pending claim or losing request is a transaction concern for M5.
- **Complaints.** File every complaint under its subject consumer, including when the administrator submits on their behalf. Store at most one of the two optional contextual relationships. The opening event supplies creation attribution and time. Further events preserve transitions, applicable notes and visibility, ordered by sequence even if times match.
- **Audit.** An audit event has one retained actor account. Its target descriptor records a type, business reference and permitted context as an immutable snapshot. It supplies provenance even when an eligible target is removed. The descriptor has no foreign-entity relationship, so the diagram makes no referential claim about a historical target. Native events, such as complaint transitions and successful payments, can supply equivalent provenance directly to an administrative audit view.

## Derived and historical decisions

| Value | Classification | Source and M3 implication |
| --- | --- | --- |
| Electricity consumption | Derived on demand | Exact difference of the linked immutable readings. Sum of posted energy units must reconcile. |
| Energy charge | Derived on demand from historical facts | Sum posted energy line amounts. Never recalculate from today's tariffs or aggregate raw amounts. |
| Fixed charge | Immutable historical business fact | The one posted FIXED line preserves actual charge. The version also has its independent configured charge. |
| Bill total | Immutable historical business fact | Calculate from rounded energy lines and fixed line at issuance. Preserve the authoritative posted total and verify reconciliation. Examine actual dependencies and redundancy in M3. |
| Due date | Immutable historical business fact | Set from issued date and the approved 15-calendar-day rule, then preserve the assigned obligation. |
| Total paid | Derived on demand | Sum successful payments. No payments yields zero. |
| Outstanding balance | Derived on demand | Issued total minus total paid at one read snapshot. |
| Payment status | Derived on demand | Classify zero balance as PAID, positive balance with zero paid as UNPAID, otherwise PARTIALLY_PAID. |
| Overdue classification | Derived on demand | Business date greater than due date and a positive balance. |
| Current tariff and version end | Derived on demand | Locate published start containing the date. Next published start determines the exclusive end. |
| Complaint current status | Derived on demand | Latest event by complaint-local sequence. Historical transition facts remain immutable. Any future cached status needs a justification and consistency check. |
| Complaint resolution duration | Report-only aggregate or projection | For any resolution event, elapsed time from the initial OPEN event to that RESOLVED event; keep reopened episodes visible. M11 decides whether to expose a group summary or only individual values. |
| Consumer-level consumption totals | Report-only aggregate | Sum the consumption of authorized issued meter-months. Group by billed month and owner, with independent payment aggregation. |

Calculated values need a dependency analysis and a reason for retention. A posted financial fact has its own business meaning after issuance. The existence of a calculation alone says nothing about 3NF. Future caching, storage for expiring sessions, report projections and diagnostic logging are downstream technical choices. Transient draft forms, checkboxes, chart filters, payment attempts that never committed, rate limits and services do not add conceptual business entities.
