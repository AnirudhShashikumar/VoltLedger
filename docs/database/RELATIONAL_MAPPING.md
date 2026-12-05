# Conceptual-to-relational mapping

The Chen review found **no required corrections**. The complete diagram and overview were rendered and inspected. Counts were 13 entities, 22 relationships, 22 conceptual constraints, and 23 reviewed M2 scenarios. The overview remains labelled as an overview. The [conceptual draft](../academic/CHAPTER_04_CONCEPTUAL_DESIGN.md), [Chen exports](ER_DIAGRAM_GUIDE.md) and M1 business behavior are preserved. Logical derivation choices below change representation only.

## Entity mapping

Every type maps to one relation. The [data dictionary](DATA_DICTIONARY.md) is authoritative for required and optional columns and historical fields. The [key register](KEYS_AND_CONSTRAINTS.md) gives every selected key and FK name.

| Conceptual type → relation | Conceptual identifier → preserved key | Rationale and historical/derived disposition |
| --- | --- | --- |
| CONSUMER → consumers | Consumer reference → consumer_ref | Separate operational profile and immutable identity. Optional phone. |
| USER_ACCOUNT → user_accounts | Account reference → account_ref; normalized login → login_email | Retain actor identity and verifier. Nullable unique consumer association determines role. |
| ENROLLMENT_INVITATION → enrollment_invitations | Invitation reference → invitation_ref | Retain issuer, subject, intended login and outcome times. Verifier optional after cleanup. Expiry and resulting account derive. |
| METER → meters | Serial → serial_number | Preserve owner and optional predecessor, commissioning and retirement dates. Service state derives. |
| METER_READING → meter_readings | Meter + kind/month slot → (meter_id,slot_month,reading_kind) | Keep identity and recorded instant. Verify actual date on intake and reconstruct canonical capture date. Preserve value once pinned. |
| TARIFF_VERSION → tariff_versions | Version reference → version_ref | Optional draft effective month and fixed charge become mandatory at publication. History freezes. End and status derive. |
| TARIFF_SLAB → tariff_slabs | Version + ordinal → (tariff_version_id,slab_no) | Surrogate simplifies item FK. Bounds and rate preserved. NULL upper means unbounded. |
| BILL → bills | Bill reference → bill_ref; meter + month → (meter_id,billing_month) | Store tariff, readings, total and assigned due date. Issue date and query values derive under M1's fixed policy. |
| BILL_ITEM → bill_items | Bill + line ordinal → composite PK | Preserve posted amount. Nullable slab distinguishes line kind; derive allocated units and unit rate from pinned inputs. |
| PAYMENT → payments | Payment reference → payment_ref; receipt and account/token also unique | Preserve exact amount, time, actor, bill and receipt. Method is SIMULATED. |
| COMPLAINT → complaints | Complaint reference → complaint_ref | General, meter and bill subject paths are exclusive. Preserve submitted content. Creation and current state come from events. |
| COMPLAINT_EVENT → complaint_events | Complaint + sequence → composite PK | Sequence gives previous status. Store new status, actor, instant and optional note/visibility. |
| AUDIT_EVENT → audit_events | Audit reference → audit_ref | Durable append-only actor and historical target descriptor. Optional approved reason/summary. No target FK. |

## All conceptual relationships

NN denotes NOT NULL and N nullable. FK IDs refer to the [referential actions register](REFERENTIAL_ACTIONS.md). All named FK parents are primary keys.

| M2 ID | Participating relations, placement and strategy | Nullability, uniqueness and participation |
| --- | --- | --- |
| R01 | user_accounts.consumer_id → consumers via F01 | N, unique when present. Consumer roles require a link by construction; privileged bootstrap uses NULL. |
| R02 | enrollment_invitations.consumer_id → consumers via F02 | NN. One subject per grant. Past invitations allowed; one live pending and one redeemed under CC-02. |
| R03 | enrollment_invitations.issuer_account_id → user_accounts via F03 | NN, many grants per issuer. Authority checked at issuance. |
| R04 | invitation → account by shared consumer via F02 and F01, with redeemed_at present | At most one redeemed per consumer and one retained account per consumer. Redemption/account creation atomic. Other grants have no result. |
| R05 | meters.consumer_id → consumers via F04 | NN; any number of meters each retaining one lifetime owner. |
| R06 | meters.predecessor_meter_id → meters via F05 | N and unique when present. Check same owner, nonself and boundary dates. |
| R07 | meter_readings.meter_id → meters via F06 | NN, identifying slot alternate key. Commissioned meter has one baseline by atomic creation and guarded lifecycle. |
| R08 | bills.meter_id → meters via F08 | NN; meter/month alternate key. Issue only for fully active completed month. |
| R09 | bills.opening_reading_id → meter_readings via F09 | NN and independently unique. Check meter, reading kind and opening slot. |
| R10 | bills.closing_reading_id → meter_readings via F10 | NN and independently unique. Check meter, distinct observations and closing slot. |
| R11 | tariff_slabs.tariff_version_id → tariff_versions via F07 | NN; contextual slab ordinal alternate key. Require complete bands on publication. |
| R12 | bills.tariff_version_id → tariff_versions via F11 | NN; many bills per version. Check correct published as-of version. |
| R13 | bill_items.bill_id → bills via F12 | NN, identifying PK. At least one line and exactly one fixed line on issue. |
| R14 | bill_items.slab_id → tariff_slabs via F13 | N and unique per bill if present. A present slab denotes an energy line. Same version, positive derived units and complete allocations guarded on issue. |
| R15 | payments.bill_id → bills via F14 | NN, bill may have many successful payments or none. |
| R16 | payments.initiator_account_id → user_accounts via F15 | NN; token unique per account. Validate payer authority. |
| R17 | complaints.general_consumer_id → consumers via F16 for general; F17/F08/F04 and F18/F04 for contextual | Column N, conceptual subject total. Exactly one path active. Supplied subject must match resolved owner. |
| R18 | complaints.context_bill_id → bills via F17 | N, nonunique. Bill context excludes meter and general path. Check subject and actor. |
| R19 | complaints.context_meter_id → meters via F18 | N, nonunique. Meter context excludes bill and general path. Check subject and actor. |
| R20 | complaint_events.complaint_id → complaints via F19 | NN, identifying sequence PK. Create initial OPEN atomically with complaint. |
| R21 | complaint_events.actor_account_id → user_accounts via F20 | NN, many events per retained actor. Check transition, role and scope. |
| R22 | audit_events.actor_account_id → user_accounts via F21 | NN, many events per actor. Historical target descriptor has no target FK. |

Composite FKs were evaluated for R09/R10 and R14. Pairing reading references with billed meter would require a referenced unique superkey pair despite reading_id being a key. The selected simple keys and serialized meter gate leave chronology and same-meter equality to the same operation. Copying tariff_version_id into bill_items for a composite version FK would add the non-key dependency bill_id → tariff_version_id to the line relation. The selected model checks equality using the linked parent and slab during issuance.
