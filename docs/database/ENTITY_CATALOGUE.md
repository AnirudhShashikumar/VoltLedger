# Entity catalogue

Identifiers are conceptual names and tuples. A named reference is a durable business designation, independent of any future surrogate implementation. **M** means mandatory, **O** optional, **C** required when the stated condition holds, and **D** derived. Simple single-valued attributes are the default. Composite values are explicitly marked. No genuine multivalued attribute is needed; multiple readings, payments and events have their own identities.

| Entity | Class and purpose | Conceptual identifier | Alternate or conditional uniqueness | Requirements |
| --- | --- | --- | --- | --- |
| USER_ACCOUNT | Strong, supporting. Login principal and durable actor. | Account reference | Normalized login email. One consumer account per linked profile. | FR-AUTH-01, FR-AUTH-02, NFR-SEC-01 |
| ENROLLMENT_INVITATION | Strong, supporting. Admin-issued enrollment grant and redemption record. | Invitation reference | Token verifier for a live invitation is unique; one live pending invitation per profile. | FR-AUTH-01, BR-AUTH-01 |
| CONSUMER | Strong. Billing subject and profile owner. | Consumer reference | Contact fields are not identifiers. | FR-CONSUMER-01, FR-CONSUMER-02 |
| METER | Strong. Meter asset, service dates and retained ownership. | Serial number | No alternate natural identifier asserted. | FR-METER-01, BR-METER-01, BR-METER-02 |
| METER_READING | Weak. Cumulative observation at a named meter slot. | Meter serial via R07 + reading slot | At most one baseline per meter and one closing per meter/month. | FR-READING-01, FR-READING-02, BR-BILL-01 |
| TARIFF_VERSION | Strong. Draft or published definition in the shared tariff schedule. | Version reference | Effective month start uniquely identifies a published version only. | FR-TARIFF-01, BR-TARIFF-01, BR-TARIFF-02 |
| TARIFF_SLAB | Weak. One ordered band of a version. | Version reference via R11 + slab number | (Version, lower bound) unique in a published continuous schedule. | FR-TARIFF-01, BR-TARIFF-01 |
| BILL | Strong. Issued financial obligation and authoritative total. | Bill reference | Billed meter via R08 + Billing month. | FR-BILL-01, FR-BILL-02, BR-BILL-01, BR-BILL-03 |
| BILL_ITEM | Weak. Posted fixed or energy line. | Bill reference via R13 + line number | At most one line for each applied slab per bill and exactly one FIXED line. | FR-BILL-02, BR-BILL-02, BR-BILL-03 |
| PAYMENT | Strong. Immutable successful simulated payment. | Payment reference | Receipt reference; initiating account via R16 + retry token. | FR-PAYMENT-01, BR-PAYMENT-01, BR-PAYMENT-02 |
| COMPLAINT | Strong. Consumer support case. | Complaint reference | No alternate identified. | FR-COMPLAINT-01, BR-COMPLAINT-01 |
| COMPLAINT_EVENT | Weak. Initial case event or subsequent transition. | Complaint reference via R20 + sequence | First event is sequence 1; event time alone is not unique. | FR-COMPLAINT-01, FR-COMPLAINT-02, BR-COMPLAINT-02 |
| AUDIT_EVENT | Strong. Durable administrative or business attribution event. | Audit reference | No uniqueness assumption for actor/action/time alone. | FR-AUDIT-01, NFR-AUDIT-01, BR-RETENTION-01 |

## USER_ACCOUNT

Created during authorized admin setup or on successful invited enrollment. Administrators have no consumer profile link. A consumer account has one retained link. Access status and credential may change through authorized actions; role and association stay fixed within scope. Deactivation revokes access and preserves the account as a historical actor. Application deletion is prohibited.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Account reference | M, key | Stable principal designation used in attribution. |
| Login email | M, alternate | Normalized login identifier. Fixed after consumer enrollment. |
| Role | M | ADMINISTRATOR or CONSUMER. |
| Access state | M | Enabled or disabled login state. Separate from consumer business status. |
| Credential verifier | M | Protected password hash; never the original password. |

## ENROLLMENT_INVITATION

Issued by one administrator for one active consumer profile without enrollment. May be revoked or replaced before redemption. A successful use and its resulting account remain attributable. An expired or used verifier can be retired while preserving invitation history. The subject and issuer are links rather than duplicated attributes.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Invitation reference | M, key | Stable enrollment grant designation. |
| Intended login email | M | Binds login identity before account exists. |
| Token verifier | C | Protected verifier required while the invitation is redeemable. |
| Issued at; Expires at | M each | UTC issuance and expiration, 24 hours apart. |
| Revoked at; Redeemed at | O each | Exclusive terminal event times where applicable. Redemption corresponds to R04. |

## CONSUMER

An administrator can create the profile before invitation or meter service. A consumer can update eligible profile fields while operationally active. The profile cannot be physically removed after enrollment or business dependencies. Deactivate only under the approved meter, billing and balance rules.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Consumer reference | M, key | Stable subject designation. |
| Display name | M | Name shown on consumer profile. |
| Contact phone | O | Approved profile contact field, independent of login identity. |
| Operational state | M | Active or deactivated for new business operations. |

## METER

Every persisted meter, including drafts, has exactly one owner via R05. The serial is unique and remains reserved after commissioning/retirement. Commission with a baseline at the boundary. Retire with a valid final closing. A replacement relation preserves lineage without pooling readings. Only an unused draft satisfying the lifecycle policy is deletable.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Serial number | M, key | Globally unique meter asset identity among retained meters. |
| Commissioned from | C | First active local date, fixed at commissioning. |
| Retired on | C | First inactive local date when retired. |
| Service state | D | Draft without commissioning, commissioned before retirement, retired after recorded boundary. |

## METER_READING

Exists only for one meter and slot, keyed by R07. A baseline is created with commissioning. A closing records a specific month-end capture. Late entry and correction require chronological checks and applicable audit. Reading values can be corrected only before pinning; identity and observed date do not change. Only a dependency-free eligible latest unbilled closing can be deleted.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Reading slot | M, composite partial key | Pair of Reading kind and Slot month. Both form the discriminator within the meter. |
| Reading kind | M, component | BASELINE or CLOSING. |
| Slot month | M, component | Opening context month for a baseline, measured billing month for a closing. |
| Capture date | M | Local calendar date of actual observation. |
| Cumulative kWh | M | Exact non-negative cumulative reading; not period usage. |
| Recorded at | M | Original acceptance instant in UTC, distinct from capture. |

## TARIFF_VERSION

Starts as an editable draft. Published values freeze when publication is accepted. Publication appends to the ordered shared schedule. Supersession is derived from dates. Only an unpublished, unused draft can be deleted with its exclusively owned draft bands.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Version reference | M, key | Distinguishes versions despite edits to draft dates or labels. |
| Version name | M | Descriptive draft/version label. |
| Effective month | C | Local first day when published. Can be proposed during drafting. |
| Configured fixed INR | C | Fixed amount defined before a draft can publish. |
| Published at | O | Publication instant. Absence denotes draft. |
| Exclusive end | D | Next published version's start when one exists. |
| Tariff state | D | Draft, scheduled, active or superseded as of a date. |

## TARIFF_SLAB

A band belongs to its tariff version by R11 and cannot exist independently. Draft bands may be edited/reordered or discarded. Published bands are immutable. One open-ended final slab and continuous positive finite widths are publication conditions.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Slab number | M, partial key | Ordinal within the version. |
| Lower kWh | M | Earliest quantity in the interval. |
| Upper kWh | O | Exclusive bound; absent for open-ended band. |
| INR per kWh | M | Exact unit charge for the band. |

## BILL

Exists only once issued with the billed meter, opening and closing readings, applied published tariff, one or more posted lines and issued totals. This domain fact is immutable. Use the meter's retained owner to find the billed consumer. Payment and ageing views change through successful posting and calendar events.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Bill reference | M, key | Issued financial reference. |
| Billing month | M, alternate component | Local calendar month, paired with billed meter. |
| Issue date; Due date | M each | Committed local dates; due date assigned at issue. |
| Posted total INR | M | Authoritative issued amount. |
| Consumption kWh; Energy charge INR | D each | Input difference and sum of posted energy lines. |
| Paid total INR; Outstanding INR | D each | Successful payment sum and posted total less that sum. |
| Payment status; Overdue flag | D each | Settlement and separate ageing classifications, per the business rules. |

## BILL_ITEM

A line exists only under an issued bill, via R13. Preserve actual rounded amount and applied units. ENERGY lines use one slab link via R14. FIXED lines use no slab. Bill issuance records these together and later mutation/deletion is prohibited.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Line number | M, partial key | Posted line ordinal within the bill. |
| Charge kind | M | ENERGY or FIXED. |
| Allocated kWh | C | Positive allocation on an ENERGY line only. |
| Posted line INR | M | Exact rounded line charge, including the fixed line. |
| Applied unit rate | D | ENERGY rate from the immutable referenced slab. |

## PAYMENT

A successful simulated posting exists only with a bill and initiating account. Positive exact amount, balance and replay rules apply before success. The completed posting, receipt reference and replay identity remain immutable. A retry can be answered from this posting. There is no successful record for a rollback, failed validation or losing payment attempt.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Payment reference | M, key | Globally unique successful posting designation. |
| Receipt reference | M, alternate | Unique original receipt designation. |
| Retry token | M, alternate component | Scoped to the initiating account, not to a given bill. |
| Posted INR | M | Exact positive posted amount. |
| Method | M | Canonical simulated method. |
| Posted at | M | UTC posting instant; local date derived for revenue. |

## COMPLAINT

A subject consumer is required. At creation the case has exactly one initial OPEN event. An optional contextual link can be a bill or meter owned by its subject. An administrator may open on an active consumer's behalf. Historical content and events are retained. Role-authorized status changes append events.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Complaint reference | M, key | Stable service case designation. |
| Subject; Description | M each | Case summary and customer-visible submitted content. |
| Opened at | D | Time of the initial OPEN event. |
| Current status | D | New status of the latest event by sequence. |

## COMPLAINT_EVENT

Every event depends on its complaint via R20 and has one actor via R21. The first event establishes OPEN, with no prior status. All later events require legal edges and note handling. Events are immutable and retained after closure or account deactivation.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Event sequence | M, partial key | Monotonic ordinal within complaint, starting at 1. |
| Previous status | C | Present for transitions following the initial event. |
| New status | M | OPEN for creation or a permitted transition result. |
| Event at | M | UTC instant; sequence settles ordering ties. |
| Event note | C | Resolution and reopening require a note. Other valid edges may have none. |
| Note visibility | C | If note exists, record whether it can be shown to the consumer. A resolution note is consumer-visible. |

## AUDIT_EVENT

Exists independently of the continued availability of an audited operational target. It has one retained acting account, records successful business actions with safe contextual details, and remains immutable. A failed or rolled-back mutation does not appear as a successful audit event. Native payment and complaint events can provide their own provenance without duplicate generic events.

| Attribute | Status | Meaning |
| --- | --- | --- |
| Audit reference | M, key | Stable evidence event designation. |
| Action | M | Human-meaningful event class, such as publication or deletion. |
| Event at | M | UTC attribution instant. |
| Target descriptor | M, composite | Target type and safe business reference as observed at action time. |
| Target type; Target reference | M each, components | Class and recorded identifier together describe the audited target. They are historical values. |
| Reason; Safe change summary | C each | Required as applicable to actions such as correction, late entry and deletion. Restrict content to approved safe evidence. |
