# Referential actions and deletion policy

Each of the 21 FKs references a parent primary key with matching `BIGINT UNSIGNED` type. D2's migration specifies `ON DELETE NO ACTION ON UPDATE NO ACTION`. Both executed schemas reported `NO ACTION` in `INFORMATION_SCHEMA`, and an isolated delete case confirmed immediate restrictive behavior. The register uses “Restrict” for that effective behavior. MySQL may omit default clauses from `SHOW CREATE TABLE`. [MySQL 8.4 foreign key actions](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) · [Physical verification](PHYSICAL_SCHEMA_VERIFICATION.md)

| ID | Constraint name | Child field | Parent field | Null | On delete / update | Lifecycle reason |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | fk_accounts_consumer | user_accounts.consumer_id | consumers.consumer_id | N | Restrict / Restrict | Preserve established consumer-account history; admin branch has no link. |
| F02 | fk_invites_consumer | enrollment_invitations.consumer_id | consumers.consumer_id | NN | Restrict / Restrict | Former grants remain dependencies even after verifier cleanup. |
| F03 | fk_invites_issuer | enrollment_invitations.issuer_account_id | user_accounts.account_id | NN | Restrict / Restrict | Retain responsible account. |
| F04 | fk_meters_consumer | meters.consumer_id | consumers.consumer_id | NN | Restrict / Restrict | Preserve lifelong owner and bill subject. |
| F05 | fk_meters_predecessor | meters.predecessor_meter_id | meters.meter_id | N | Restrict / Restrict | Retain predecessor history when linked. |
| F06 | fk_readings_meter | meter_readings.meter_id | meters.meter_id | NN | Restrict / Restrict | Retain identity of observations. |
| F07 | fk_slabs_version | tariff_slabs.tariff_version_id | tariff_versions.tariff_version_id | NN | Restrict / Restrict | Draft cleanup is explicit and guarded; published bands stay. |
| F08 | fk_bills_meter | bills.meter_id | meters.meter_id | NN | Restrict / Restrict | Issued obligations always identify original meter. |
| F09 | fk_bills_opening | bills.opening_reading_id | meter_readings.reading_id | NN | Restrict / Restrict | Protect pinned opening input from delete and key changes. |
| F10 | fk_bills_closing | bills.closing_reading_id | meter_readings.reading_id | NN | Restrict / Restrict | Protect pinned closing input independently. |
| F11 | fk_bills_version | bills.tariff_version_id | tariff_versions.tariff_version_id | NN | Restrict / Restrict | Preserve applied historical version. |
| F12 | fk_items_bill | bill_items.bill_id | bills.bill_id | NN | Restrict / Restrict | Parent financial fact cannot disappear beneath lines. |
| F13 | fk_items_slab | bill_items.slab_id | tariff_slabs.slab_id | N | Restrict / Restrict | Preserve energy lineage; fixed lines have no slab. |
| F14 | fk_payments_bill | payments.bill_id | bills.bill_id | NN | Restrict / Restrict | Successful money records retain obligation. |
| F15 | fk_payments_initiator | payments.initiator_account_id | user_accounts.account_id | NN | Restrict / Restrict | Retain payer identity and token scope. |
| F16 | fk_complaints_general | complaints.general_consumer_id | consumers.consumer_id | N | Restrict / Restrict | Preserve direct general-case subject when active. |
| F17 | fk_complaints_bill | complaints.context_bill_id | bills.bill_id | N | Restrict / Restrict | Preserve contextual bill and the derived subject. |
| F18 | fk_complaints_meter | complaints.context_meter_id | meters.meter_id | N | Restrict / Restrict | Preserve contextual meter and derived subject. |
| F19 | fk_events_complaint | complaint_events.complaint_id | complaints.complaint_id | NN | Restrict / Restrict | Preserve support case for its complete history. |
| F20 | fk_events_actor | complaint_events.actor_account_id | user_accounts.account_id | NN | Restrict / Restrict | Maintain attribution after access revocation. |
| F21 | fk_audit_actor | audit_events.actor_account_id | user_accounts.account_id | NN | Restrict / Restrict | Preserve actor identity; historical targets themselves are descriptors. |

The restrictive action protects parents, not all direct child mutations. Runtime grants and guarded operations must enforce immutability of published tariffs, issued bills and bill lines, payments, complaint events and audit records. Keep explicit stable key policies even when a row has no dependants. Application-level authorization controls account access separately from operational consumer deactivation.

## Legitimate DELETE paths

- **Consumer:** Under a consumer lock, check active unused status and absence of any current or historical invite/account, meter or direct case. No owned meter implies no linked bills, payments or contextual cases through those meters. Delete eligible profile and append audit with historical reference in one transaction.
- **Meter:** Under owner/meter coordination, allow only a previously uncommissioned unused draft with no readings, bills, successor/predecessor participation, complaint or other dependency. Leave historical meters in place.
- **Tariff:** Lock version and verify draft and unused. Explicitly delete its exclusive draft bands after eligibility validation, then delete version and audit in one transaction. Never use a general cascade.
- **Reading:** Only the current latest unused closing, unpinned in either role and not the required retirement close. Recheck meter timeline and current pins under the same authority as issuance and correction. A missing slot can affect future issuance and is an explicit authorized, audited choice.
- **Immutable events:** Protect financial posts, support history, provisioned accounts, invitation history and audit rows from generic deletes. Token/verifier cleanup is a restricted field update after its lifetime.

Use two real DELETE demonstrations when approved in M4/M9: a successful unused consumer deletion with durable audit and a rejected delete of a consumer with an invitation or meter. Never repeat destructive probes on the development dataset.
