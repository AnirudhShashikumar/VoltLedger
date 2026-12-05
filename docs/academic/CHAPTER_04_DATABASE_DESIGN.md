# CHAPTER 4 DATABASE DESIGN

The conceptual design of the Electricity Bill Management System identifies the data necessary to associate electricity charges with measured consumption and to preserve the outcomes of billing, payment and complaint operations. It describes business entities and their relationships through a standard Chen entity relationship model.

The original [M2 conceptual draft](CHAPTER_04_CONCEPTUAL_DESIGN.md) is retained separately. This consolidated draft adds the M3 logical schema, which is still awaiting database implementation.

## 4.1 Entity Relationship Diagram

Fig. 4.1 summarizes the principal workflow. A consumer can own multiple meters, with one owner per meter. Each commissioned meter has a baseline reading and can have multiple monthly closing readings. An issued bill corresponds to one meter and month, refers to its opening and closing observations, and uses one applicable published tariff version. A bill can have several successful payments or none. A complaint belongs to one consumer and begins with an OPEN history event.

![VoltLedger core Chen ER overview](../database/diagrams/voltledger-chen-report-overview.png)

**Fig. 4.1 Entity Relationship Diagram**

Rectangles represent independent entity types. Double rectangles and double diamonds show entity types whose identifiers include the identifier of an owning entity. The diagram uses minimum and maximum participation at each end and double lines for total participation. The [complete Chen ER diagram](../database/diagrams/voltledger-chen-complete.svg) supplies the detailed relationships and attribute ellipses for all 13 types, including both distinct reading roles, line-to-slab linkage, enrollment and complaint events. The independent opening and closing relationships allow one observation to close a particular month and open the immediately subsequent month.

A tariff change creates a new published version. The original version and posted charge lines remain attributable to each prior bill. Complaint context can refer to an owned bill, an owned meter, or neither. The exclusivity and ownership conditions are part of the [conceptual constraint catalogue](../database/CONCEPTUAL_CONSTRAINTS.md) because ordinary cardinalities alone cannot express that combination.

## 4.2 Entities and Attributes

Table 4.1 summarizes the chosen identifiers and the main relationships. Weak types use their owner's reference plus a discriminator local to that owner. The [entity catalogue](../database/ENTITY_CATALOGUE.md) supplies the complete attribute definitions and alternate identifiers.

**Table 4.1 Entities and Attributes**

| Entity | Conceptual identifier and selected attributes | Key relationships |
| --- | --- | --- |
| User account | **Account reference**; login email, role, access state | Enrolls consumer, issues invitation, attributes payment and history |
| Enrollment invitation | **Invitation reference**; intended login email, expiry and redemption dates | Issued by account for consumer; optional result account |
| Consumer | **Consumer reference**; name, contact phone, operational state | Optional account, meter ownership, complaint subject |
| Meter | **Serial number**; commissioned and retired dates | Owned by consumer, records readings, associated with bills and possible successor |
| Meter reading | **Meter serial + reading slot**; capture date, cumulative kWh | Identified by meter; opens or closes eligible bills |
| Tariff version | **Version reference**; effective month, fixed charge, publication | Defines slabs and applies to bills |
| Tariff slab | **Version reference + slab number**; bounds, unit rate | Identified by version; may price several energy lines |
| Bill | **Bill reference**; billing month, due date, posted total | Has meter, both readings and exact tariff; contains lines; receives payments |
| Bill item | **Bill reference + line number**; charge kind, units and posted amount | Identified by bill; energy line links to one slab |
| Payment | **Payment reference**; receipt reference, amount, posting instant | Settles one bill; attributed to initiating account |
| Complaint | **Complaint reference**; subject and description | Belongs to consumer; optional bill or meter context; has events |
| Complaint event | **Complaint reference + sequence**; status, time, note | Identified by complaint; one acting account |
| Audit event | **Audit reference**; action, time, historical target descriptor | Attributed to one account even after target deletion |

## 4.3 Relational Schema

The conceptual types map to thirteen base relations in the [logical schema](../database/RELATIONAL_SCHEMA.md). Strong entities use stable internal identifiers and preserve business identifiers as alternate keys. Weak readings and slabs preserve their owning relation and discriminator as an alternate key, while bill lines and complaint events use identifying composite primary keys. Most one-to-many relationships map through foreign keys. The two bill-reading roles are distinct mandatory FK columns with independent uniqueness. An invitation result and contextual complaint owner can be obtained through the corresponding authorized paths.

The following overview shows principal FK-to-PK arrows for Fig. 4.2. The [complete relational diagram](../database/diagrams/voltledger-relational-complete.svg) shows all relations, attributes and foreign keys.

![VoltLedger relational schema overview](../database/diagrams/voltledger-relational-overview.png)

**Fig. 4.2 Relational Schema Diagram**

## 4.4 Normalisation

An unnormalized billing record contains scalar consumer, meter and reading facts alongside two independent repeating groups: posted charges and successful payments. For the January example, five charge lines and two payments generate ten joined rows if flattened into a product. Summing over those rows double-counts amounts. In 1NF, one header and two independent atomic detail streams preserve the children under their own identities.

The 1NF charge stream with key (BillRef,LineNo) initially includes billed meter and month, which depend only on BillRef. In 2NF, those values move to the header, so line facts depend on the complete identifying pair. A copied consumer name in the header instead depends transitively through billed meter and consumer. In 3NF, the owner profile, measured readings, tariff version and tariff slabs have their own relations. Receipt reference and account/token remain keys of the successful payment.

The parent joins are lossless for descriptor splits because their intersections contain the appropriate parent determinant. Optional child collections are reconstructed separately. Every base relation meets 3NF under the [documented FD basis](../database/FUNCTIONAL_DEPENDENCIES.md). Allocated units are derived from pinned readings and the tariff slab so the tariff and quantity do not form a non-key determinant of a stored amount. The stored issued total is a historical obligation reconciled to the child amounts; the two values can be verified across relations without assuming a non-key FD within bills. [Worked example](../database/NORMALIZATION_ANALYSIS.md).

## 4.5 Constraints

The design proposes scalar domains, primary-key identity, restrictive foreign-key behavior, business uniqueness and same-row shape checks. For example, the slot key prevents duplicate observations in a meter/month/category, and a scoped unique guard separately limits each meter to one baseline. A complaint has one subject anchor, with the owner derived from the contextual bill or meter when present. Exact amount limits, same-meter and same-version checks, tariff continuity, state transitions and payment idempotency also require guarded operations as recorded in the [enforcement matrix](../database/CONSTRAINT_ENFORCEMENT_MATRIX.md).

The following tables summarize the proposed columns. Detailed defaults, sensitivity, domains and synthetic examples are maintained in the [full data dictionary](../database/DATA_DICTIONARY.md). ID means BIGINT UNSIGNED, B marks an exact collation, AK is an alternate key, and UQ denotes uniqueness. NN is NOT NULL and N is nullable. All constraints remain subject to live verification.


**Table 4.2 Description of consumers**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| consumer_id | ID | NN/generated, PK | Stable internal identity |
| consumer_ref | VARCHAR(32) B | NN/—, AK | Immutable nonempty reference |
| display_name | VARCHAR(120) | NN/—, — | Trimmed nonempty; authorized update |
| contact_phone | VARCHAR(25) | N/NULL, — | Optional authorized contact field |
| operational_state | VARCHAR(11) B | NN/ACTIVE, — | ACTIVE or DEACTIVATED; guarded transition |

**Table 4.3 Description of user_accounts**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| account_id | ID | NN/generated, PK | Stable actor |
| account_ref | VARCHAR(32) B | NN/—, AK | Immutable canonical reference |
| login_email | VARCHAR(254) B | NN/—, AK | Canonical normalized login, immutable in first release |
| credential_verifier | VARBINARY(255) | NN/—, — | Nonempty salted encoded verifier; rotate on password change |
| consumer_id | ID | N/NULL, FK F01, scoped UQ | Profile link, immutable. NULL only under authorized admin bootstrap |
| access_state | VARCHAR(8) B | NN/ENABLED, — | ENABLED or DISABLED; retains identity |

**Table 4.4 Description of enrollment_invitations**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| invitation_id | ID | NN/generated, PK | Stable invitation identity |
| invitation_ref | VARCHAR(32) B | NN/—, AK | Immutable grant reference |
| consumer_id | ID | NN/—, FK F02, scoped redeemed key | Original immutable subject |
| issuer_account_id | ID | NN/—, FK F03 | Issuing admin retained for attribution |
| intended_login_email | VARCHAR(254) B | NN/—, — | Canonical invited login snapshot, immutable |
| token_verifier | BINARY(32) | N/NULL, scoped UQ | Sized digest/keyed verifier; required on issue and eligible for later cleanup |
| issued_at | DATETIME(6) UTC | NN/—, — | Immutable, expiry derives at +24h |
| revoked_at | DATETIME(6) UTC | N/NULL, — | Terminal if set, at or after issuance |
| redeemed_at | DATETIME(6) UTC | N/NULL, — | Terminal, prior to expiry, atomic with account |

**Table 4.5 Description of meters**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| meter_id | ID | NN/generated, PK | Stable asset identity |
| serial_number | VARCHAR(64) B | NN/—, AK | Immutable serial reserved while retained |
| consumer_id | ID | NN/—, FK F04 | Immutable lifetime owner including draft |
| predecessor_meter_id | ID | N/NULL, FK F05, scoped UQ | Optional prior asset; one successor per predecessor |
| commissioned_from | DATE | N/NULL, — | Local first-day boundary set once on activation |
| retired_on | DATE | N/NULL, — | First inactive local date, later month start, set once |

**Table 4.6 Description of meter_readings**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| reading_id | ID | NN/generated, PK | Stable identity for either input role |
| meter_id | ID | NN/—, FK F06, composite AK | Owning meter; immutable |
| slot_month | DATE | NN/—, composite AK | Month-start encoding, immutable |
| reading_kind | VARCHAR(8) B | NN/—, composite AK, scoped baseline rule | BASELINE or CLOSING; derives capture date from slot |
| cumulative_kwh | DECIMAL(12,3) | NN/—, — | Nonnegative, corrections only within chronological bounds and while unpinned |
| recorded_at | DATETIME(6) UTC | NN/—, — | Original acceptance instant, fixed after correction |

**Table 4.7 Description of tariff_versions**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| tariff_version_id | ID | NN/generated, PK | Stable version identity |
| version_ref | VARCHAR(32) B | NN/—, AK | Immutable draft/published reference |
| version_name | VARCHAR(120) | NN/—, — | Trimmed nonempty, editable in draft |
| effective_month | DATE | N/NULL, scoped published UQ | First day, required at publication, then immutable |
| configured_fixed_inr | DECIMAL(12,2) | N/NULL, — | Nonnegative, required at publication, then immutable |
| published_at | DATETIME(6) UTC | N/NULL, — | NULL signifies draft; set once to publish |

**Table 4.8 Description of tariff_slabs**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| slab_id | ID | NN/generated, PK | Stable band target for posted items |
| tariff_version_id | ID | NN/—, FK F07, composite AK | Owning version |
| slab_no | BIGINT UNSIGNED | NN/—, composite AK | Positive ordinal, frozen at publication |
| lower_kwh | DECIMAL(12,3) | NN/—, scoped published uniqueness within version | Inclusive nonnegative bound |
| upper_kwh | DECIMAL(12,3) | N/NULL, — | Exclusive bound greater than lower; NULL is open end |
| rate_inr_per_kwh | DECIMAL(8,4) | NN/—, — | Exact nonnegative rate frozen on publication |

**Table 4.9 Description of bills**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| bill_id | ID | NN/generated, PK | Issued record identity |
| bill_ref | VARCHAR(32) B | NN/—, AK | Immutable bill number |
| meter_id | ID | NN/—, FK F08, composite AK | Billed meter and owner of both inputs |
| billing_month | DATE | NN/—, composite AK | Completed local month, encoded by first day |
| opening_reading_id | ID | NN/—, FK F09, AK | Unique in opening role, pins exact observation |
| closing_reading_id | ID | NN/—, FK F10, AK | Unique in closing role, distinct from opening |
| tariff_version_id | ID | NN/—, FK F11 | Exact applied published version |
| due_date | DATE | NN/—, — | Assigned immutable due date; issue date derives at −15 local days |
| posted_total_inr | DECIMAL(16,2) | NN/—, — | Nonnegative, reconciled to posted lines |

**Table 4.10 Description of bill_items**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| bill_id | ID | NN/—, PK component, FK F12, scoped UQs | Owning bill |
| line_no | BIGINT UNSIGNED | NN/—, PK component | Positive within bill |
| slab_id | ID | N/NULL, FK F13, scoped (bill,slab) UQ | Present on energy lines; NULL on fixed |
| posted_line_inr | DECIMAL(16,2) | NN/—, — | Nonnegative authoritative rounded line charge |

**Table 4.11 Description of payments**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| payment_id | ID | NN/generated, PK | Successful posting identity |
| payment_ref | VARCHAR(32) B | NN/—, AK | Immutable canonical payment reference |
| receipt_ref | VARCHAR(32) B | NN/—, AK | Immutable original receipt |
| bill_id | ID | NN/—, FK F14 | Bill receiving funds |
| initiator_account_id | ID | NN/—, FK F15, composite AK | Retained authorized payer |
| request_token | VARBINARY(128) | NN/—, composite AK | Nonempty opaque correlation bytes, exact compare, excluded from audit output |
| posted_inr | DECIMAL(16,2) | NN/—, — | Positive exact immutable amount |
| posted_at | DATETIME(6) UTC | NN/—, — | Posting instant; local paid date derives |

**Table 4.12 Description of complaints**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| complaint_id | ID | NN/generated, PK | Stable case identity |
| complaint_ref | VARCHAR(32) B | NN/—, AK | Immutable case reference |
| general_consumer_id | ID | N/NULL, FK F16 | Direct subject only for a general case |
| context_bill_id | ID | N/NULL, FK F17 | Bill and hence owner when active path |
| context_meter_id | ID | N/NULL, FK F18 | Meter context and owner when active path |
| subject | VARCHAR(120) | NN/—, — | Nonempty submitted subject |
| description | VARCHAR(1000) | NN/—, — | Nonempty submitted text, historical content |

**Table 4.13 Description of complaint_events**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| complaint_id | ID | NN/—, PK component, FK F19 | Event owner |
| event_seq | BIGINT UNSIGNED | NN/—, PK component | Positive, contiguous from 1 in one complaint |
| actor_account_id | ID | NN/—, FK F20 | Retained acting account |
| new_status | VARCHAR(11) B | NN/—, — | OPEN, IN_PROGRESS, RESOLVED or CLOSED |
| event_at | DATETIME(6) UTC | NN/—, — | Event instant, order by sequence |
| event_note | VARCHAR(1000) | N/NULL, — | Nonblank if present; required for resolution/reopen |
| note_visibility | VARCHAR(8) B | N/NULL, — | CONSUMER or INTERNAL when note exists; resolution CONSUMER |

**Table 4.14 Description of audit_events**

| Column name | Data type | Constraint | Description |
| --- | --- | --- | --- |
| audit_id | ID | NN/generated, PK | Independent event identity |
| audit_ref | VARCHAR(32) B | NN/—, AK | Immutable evidence reference |
| actor_account_id | ID | NN/—, FK F21 | Retained actor |
| action_code | VARCHAR(32) B | NN/—, — | Allowlisted business action |
| occurred_at | DATETIME(6) UTC | NN/—, — | Committed event instant |
| target_kind | VARCHAR(24) B | NN/—, — | Allowlisted descriptor type, no target FK |
| target_ref | VARCHAR(160) B | NN/—, — | Historical business reference or bounded contextual representation |
| reason | VARCHAR(1000) | N/NULL, — | Safe reason where required by action |
| safe_change_summary | VARCHAR(1000) | N/NULL, — | One bounded redacted narrative with approved fields only |
