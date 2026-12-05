# Conceptual model validation

This is a requirements and notation walkthrough against the approved M1 contract. PASS means the example can be represented with correct identity, participation and constraints, including stated rejection cases. No database or application tests were executed.

## Walkthrough fixture

Use consumers C1, C2 and unlinked C3; administrator A1; invitation I1 and consumer account U1 for C1. C1 owns meter M1, commissioned 1 January 2026, and may own another serial. M1 opening baseline is 1250 kWh. Its 31 January close is 1600 kWh, and its 28 February close is 1720 kWh. Published V1 uses the illustrative progressive rates; analogous V2 starts 1 March. January bill J is ₹1,825; February consumption is 120 kWh and at V1's rates totals ₹490. Use independent branches of the fixture for alternative complaint links, settlement, and retirement with outstanding. Roles and labels refer to the [relationship](RELATIONSHIP_CATALOGUE.md) and [constraint](CONCEPTUAL_CONSTRAINTS.md) catalogues.

| Scenario | Entities and relationships | Constraints and conceptual result | Review |
| --- | --- | --- | --- |
| VS-01 Admin creates consumer before enrollment | CONSUMER, USER_ACCOUNT, AUDIT_EVENT. R01 absent, R02 absent, R22 present when recorded. | CC-01, CC-21, CC-22. C3 has its own reference with no account or invitation. | PASS |
| VS-02 Consumer accepts invitation | CONSUMER, ENROLLMENT_INVITATION, USER_ACCOUNT. R01–R04. | CC-01–CC-02. I1 is issued by A1, bound to C1 and redeemed into U1 once. A second redemption cannot create U2. | PASS |
| VS-03 Consumer owns multiple meters | CONSUMER, METER. R05. | CC-04. C1 owns M1 and a distinct second serial. Each meter has one owner. | PASS |
| VS-04 Meter receives baseline | METER, METER_READING. R07. | CC-05. M1 goes from draft with zero readings to commissioned with its January baseline. Baseline key uses M1 plus the BASELINE/January slot. | PASS |
| VS-05 Meter receives monthly closing reading | METER, METER_READING. R07. | CC-06. M1 January closing 1600 uses CLOSING/January and can coexist with the baseline. A duplicate closing fails. | PASS |
| VS-06 First bill is issued | BILL, METER, METER_READING, TARIFF_VERSION, BILL_ITEM. R08–R13. | CC-08–CC-09, CC-13–CC-15. Issue J from Jan inputs after month close with tariff V1 and complete lines. A missing baseline blocks issue. | PASS |
| VS-07 Closing becomes the next opening | BILL and METER_READING for M1. R08–R10. | CC-09–CC-10. The same Jan close links once in R10 for J and once in R09 for February. February can only close with its own closing. | PASS |
| VS-08 Bill uses several tariff slabs | TARIFF_VERSION, TARIFF_SLAB, BILL, BILL_ITEM. R11–R14. | CC-11, CC-14–CC-15. Four energy lines allocate 100, 100, 100 and 50, and one fixed line has no slab. Total ₹1,825 reconciles. | PASS |
| VS-09 Publish a future tariff | TARIFF_VERSION, TARIFF_SLAB. R11; R12 only when a bill uses it. | CC-11–CC-12. V2 begins 1 March, V1 ends exclusively then by derivation; V2 need not already have a bill. | PASS |
| VS-10 Historical bill remains unchanged | BILL, TARIFF_VERSION, TARIFF_SLAB, BILL_ITEM. R11–R14. | CC-13–CC-15. J references V1 and its bands after V2 takes effect. A February bill issued in March still uses V1. | PASS |
| VS-11 Partial payment | BILL, PAYMENT, USER_ACCOUNT. R15, R16. | CC-16–CC-18. U1 pays ₹500 on J. One posting with receipt, ₹1,325 outstanding and PARTIALLY_PAID. | PASS |
| VS-12 Remaining balance settled | BILL, PAYMENT, USER_ACCOUNT. R15, R16. | CC-16. A second ₹1,325 posting makes paid total ₹1,825 and balance zero. Both receipts persist. | PASS |
| VS-13 Duplicate payment request | PAYMENT, BILL, USER_ACCOUNT. R15, R16. | CC-17. Repeating the original normalized ₹500 request by U1 yields the first receipt. Changed amount or bill with same token fails. | PASS |
| VS-14 Bill-related complaint | CONSUMER, COMPLAINT, BILL, COMPLAINT_EVENT. R17, R18, R20, R21; R19 absent. | CC-18–CC-20. C1 case refers to J, owned via M1, and begins with OPEN. | PASS |
| VS-15 Meter-related complaint | CONSUMER, COMPLAINT, METER, COMPLAINT_EVENT. R17, R19, R20, R21; R18 absent. | CC-19–CC-20. C1 case may refer to its retired M1 without reference to J. | PASS |
| VS-16 General complaint | CONSUMER, COMPLAINT, COMPLAINT_EVENT. R17, R20, R21. | CC-19–CC-20. Neither context path is required, but subject and OPEN event are required. | PASS |
| VS-17 Administrator resolves complaint | COMPLAINT, COMPLAINT_EVENT, USER_ACCOUNT. R20, R21. | CC-20. A1 starts OPEN, then resolves from IN_PROGRESS with visible note. Direct resolution from OPEN fails. | PASS |
| VS-18 Consumer reopens complaint | COMPLAINT, COMPLAINT_EVENT, USER_ACCOUNT, CONSUMER. R01, R17, R20, R21. | CC-18, CC-20. U1 reopens its RESOLVED case with reason. Resolving event remains. CLOSED cannot reopen. | PASS |
| VS-19 Retire meter with outstanding bill | METER, METER_READING, BILL, PAYMENT. R05, R07–R10, R15. | CC-03, CC-07–CC-09, CC-16. Retire M1 on 1 March after its final close. J with ₹1,325 outstanding remains payable. | PASS |
| VS-20 Unused consumer safely deleted | CONSUMER, USER_ACCOUNT, AUDIT_EVENT. No operational relationships; R22 links evidence to A1. | CC-21–CC-22. Remove C3; its reference survives only in the audit descriptor. Issuing an invitation first would block the same deletion. | PASS |
| VS-21 Account revoked, history retained | USER_ACCOUNT, CONSUMER, PAYMENT, COMPLAINT_EVENT, AUDIT_EVENT. R01, R16, R21, R22. | CC-03, CC-22. Disable U1 even with missing historical close or unpaid balance. History retains U1 and C1 linkage. | PASS |
| VS-22 Attempt to change billed reading | BILL, METER_READING, METER. R07, R09, R10. | CC-09–CC-10. January close is pinned in two roles; attempt fails even if only one role were present. | PASS |
| VS-23 Attempt to link foreign bill | CONSUMER, COMPLAINT, BILL, METER. R05, R08, R17, R18. | CC-18–CC-19. C2 as subject cannot select J because J's retained meter owner is C1. | PASS |

## Adversarial checks on the model

- **Missing endpoints:** A closing February alone creates no bill without its exact opening. A captured but unbilled later slot does not reserve a previous period.
- **Atomicity:** Only committed bill, payment and complaint events exist in this model. The runtime must prove rollback and equivalent payment replay. Crowded concurrent operations are covered by RAC-17, RAC-20–RAC-21 and RAC-29, not by relationship bounds.
- **Ownership and actor distinction:** Billing subject comes from R08/R05. R16, R21 and R22 preserve actors independently. The complaint's subject can be different from its administrator actor.
- **Audit lifetime:** An administrative audit descriptor never forces the target to stay live. Consumer authorizations use the operational owner relationships, not the descriptor.
- **Historical calculation:** Fixed charge and per-line paise reconcile with immutable posted total. Current tariff and current status remain derived; later operational changes do not rewrite issued facts.

See the [diagram guide](ER_DIAGRAM_GUIDE.md) for the rendering checks and the [project status](../planning/PROJECT_STATUS.md) for the completed M2 gate. Runtime enforcement and cases remain open for later milestones.
