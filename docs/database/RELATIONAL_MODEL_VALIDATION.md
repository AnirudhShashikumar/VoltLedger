# Logical relational model validation

The checks below walk approved scenarios against the [logical schema](RELATIONAL_SCHEMA.md), [keys](KEYS_AND_CONSTRAINTS.md) and [enforcement plan](CONSTRAINT_ENFORCEMENT_MATRIX.md). "Supported" means the proposed design represents or rejects the case with the documented mechanisms. No database, data mutation or application workflow was executed. Refer to M2's [23 conceptual scenarios](CONCEPTUAL_MODEL_VALIDATION.md) for the original history fixture and to M1 for the acceptance contract.

| ID and scenario | Logical witness / expected behavior | Proposed mechanism and verification gate |
| --- | --- | --- |
| LV-01 Consumer before enrollment | Insert profile C1 without any account or invitation. Supported. | Consumer PK/AK and no required outgoing affiliation. RAC-04; M4/M9. |
| LV-02 Issue and redeem invitation | I1 links C1+A1, creates U1 only once, R04 resolves from successful subject linkage. Supported. | F01–F03, redeemed guard, consumer lock, atomic verifier/redeemed/account mutation. RAC-01; M4/M7. |
| LV-03 Multiple meters | C1 may own M1 and M2 with distinct retained serials. Supported. | F04 nonunique, serial AK. RAC-28; M4/M9. |
| LV-04 Replacement | M1 retires at 1 March, M2 for same owner commissions at 1 March; both keep own history. Supported. | F05 and optional UQ, eligibility and exact boundary check with both asset locks. RAC-10; M5. |
| LV-05 Baseline | M1 uses BASELINE slot for first active month. One baseline required when active. Supported. | Transaction combines activation and baseline; scoped unique guard. RAC-05; M4–M5. |
| LV-06 Monthly closing | Actual January closing attaches to M1 and can enter later with appropriate audit. Supported. | Slot UQ and neighbor check. RAC-06–RAC-08; M4–M5. |
| LV-07 First issuance | January uses its own baseline and closing, V1, line items and due date. Supported. | Two distinct FKs and exact role guards in issuance transaction. RAC-05, RAC-11–RAC-12; M5. |
| LV-08 Reuse closing once as opening | Observation 302 closes January and opens February. Supported. | Separate uniqueness domains. Same within-role use rejected. RAC-17; M4–M5. |
| LV-09 Progressive slabs | 350 kWh produces ₹1,825 incl. fixed line, each official rate reached through exact slab. Supported. | Exact paise posting under approved ordering and version validation. RAC-13–RAC-14; M5. |
| LV-10 Zero use | Equal observations result in a fixed line only, including zero-configured fixed. Supported. | Distinct reading IDs can have equal values; exact fixed child required. RAC-13; M5. |
| LV-11 Historical tariff change | Publish V2 for March. January and eligible February use V1. Supported. | Functional start UQ, immutable publication, select by billed month start not issue date. RAC-16; M5. |
| LV-12 Partial payment | Post ₹500 toward ₹1,825, balance ₹1,325. Supported. | Exact positive posting, locking and receipt facts. RAC-19; M5. |
| LV-13 Full settlement | Post remaining ₹1,325; PAID is derived and both receipts persist. Supported. | Bound guarded committed aggregate, zero balance clears overdue. RAC-19, RAC-22; M5/M11. |
| LV-14 Equivalent retry | Original account, token, bill and amount resolve existing posting/receipt. Supported. | UQ actor/token, compare canonical tuple after detecting winner. RAC-20; M5/M7. |
| LV-15 Conflicting retry | Reuse actor/token with different bill or amount returns conflict. Supported. | Same global-to-actor key, different request payload fails after rollback. RAC-20–RAC-21; M5. |
| LV-16 Complaint creation | General subject, own bill context and own meter context take separate branches; create initial OPEN. Supported. | Three FKs, exact-one CHECK, subject comparison and atomic event at seq 1. RAC-23; M4–M5. |
| LV-17 Resolve and reopen | Resolve with consumer-visible note and reopen with reason under correct actor. Prior event stays available. Supported. | PK event order, complaint lock/state/actor checks and note rules. RAC-24; M5. |
| LV-18 Consumer scope | C2 cannot use C1 determination paths for bill, payment, complaint, download or meter. Supported. | Server authorization and structurally derived owner. RAC-03, RAC-30; M7/M9–M11. |
| LV-19 Account disablement | U1 loses login with unbilled readings or open financial issues, historical actor still resolves. Supported. | Distinct state fields and guarded revocation/closure. RAC-02, RAC-26; M7. |
| LV-20 Meter retirement | Final closing is retained; earlier completed month still billable and unpaid balance can be collected. Supported. | Boundary/ownership transaction and retained FK provenance. RAC-10, RAC-26; M5. |
| LV-21 Safe delete | Unused C3 profile can be removed while a consumer with grant history cannot. Supported. | Restricted deletion dependencies, guarded eligibility and transaction. RAC-04, RAC-25; M4–M5/M9. |
| LV-22 Historical audit | Delete C3 but retain actor A1 and its immutable target descriptor. Supported. | Actor FK only, append audit in same operation. RAC-35; M4–M5. |
| LV-23 Duplicate baseline | Two BASELINE rows for same meter with different months still collide. Rejected by design. | Functional UQ returns same meter ID even across months. RAC-05; M4. |
| LV-24 Duplicate closing | Two M1 January CLOSING rows collide even if acceptance time differs. Baseline and closing for same month coexist. Rejected by design. | Nonnullable composite slot UQ. RAC-07; M4. |
| LV-25 Cross-meter reading | FKs could locate M2's closing when M1 is billed, so issuance explicitly rejects it. Supported guard. | Fresh lookup under meter gate and role-specific exact month. RAC-11–RAC-12; M5. |
| LV-26 Cross-tariff energy line | V2 slab should fail under V1 bill even if both exist. Supported guard. | Compare linked slab owner version to bill version before commit. RAC-14, RAC-16; M5. |
| LV-27 Cross-consumer complaint | Submitted C2 case with C1 bill fails rather than storing a misleading dual owner. Supported guard. | Resolve subject from context and compare authorized request subject. RAC-23; M5/M7. |
| LV-28 Duplicate bill | M1 January conflicts even with a new bill reference. Duplicate opening/closing within one role also fails. Rejected by design. | Meter/month AK and two input-role AKs. RAC-17; M4–M5. |
| LV-29 Invalid optional combinations | Two/no complaint anchors, duplicate fixed row, negative line amount, published tariff missing month or grant both revoked/redeemed. Rejected by design. | Explicit null-case CHECK and scoped uniques. RAC-15, RAC-25; M4. |
| LV-30 Billed reading correction | Value on reading referenced in either role cannot be corrected or removed through the write service. Supported guard. | FK restricts delete; protected correction checks pins after acquiring same meter lock. RAC-09; M5. |
| LV-31 Precision and calendar | Test supplied integer and fractional amounts, max exact product/rounding bound, and 2 February → assigned 17 February. Supported by representation. | Exact Decimal review plus future parser & approved input cutoff. RAC-13–RAC-14, RAC-18; M5. |
| LV-32 Concurrent financial mutations | Two ₹70 requests on ₹100 leave at most one success. Missing close and failed issuance leave no partial facts. Supported guard. | Current locked balance, atomic mutation and replay handling after conflict. RAC-17, RAC-21, RAC-29; M5. |

## Checks completed in M3

- Count and trace all 13 entity mappings, 22 relationship mappings, 21 FK declarations and 22 conceptual constraint plans.
- Inspect normalized stored attributes versus determinants and guard-only relations. Independently check integer billing examples, the product/sum bounds and representative due-date arithmetic in offline verification.
- Compare visual exported field names and FK IDs to the dictionary/register and rerender deterministically. Preserve reference file hashes and verify local Markdown links.

M4 must validate proposed CHECK/functional-UQ behavior and FK metadata on MySQL 8.4.13 when approved. M5 must validate operational and concurrency scenarios using actual transactions. Those execution gates remain pending.
