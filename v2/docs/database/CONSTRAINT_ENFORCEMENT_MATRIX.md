# V2 enforcement matrix

Table constraints apply under normal integrity settings. Cross-row invariants depend on the guarded SQL operations and the privileges of the caller.

| Rule | Enforcement category | R3 case group or later gate |
| --- | --- | --- |
| Unique identifiers and refs, required fields, nonblank text, permitted statuses and methods, value ranges and safe parent deletion | PK, FK, UNIQUE, NOT NULL and named CHECKs. Exact codes use utf8mb4_0900_bin. | CN, MT, RD, TA, BL, PY, CP |
| First-of-month date | Physical CHECKs on reading and tariff month. | RD-03, TA-05 |
| Adjacent closing date, same-meter endpoints and at most one bill per role | Stored generated closing month, two composite FKs, and two alternate keys. | BL-01–04, BL-10–17, BL-21 |
| Observation eligibility, chronology and corrections | `record_reading` locks the meter and checks both neighbors, preserves the entry timestamp and rejects changes to billed readings. Issue uses the same meter lock. | RD, BL-15, BL-20, SG-04 |
| Full tariff schedule with a zero breakpoint and historical stability | Physical uniqueness and bounds, shared schedule validation and atomic publication. Issue and publication share the schema-specific named lock. Runtime tariff DML is denied. | TA-02–22 |
| Exact posted bill for an eligible period | `issue_bill` selects the exact readings and schedule under locks and posts the DECIMAL total once. | BL, SL |
| Settlement, valid date and receipt identity | Unique receipt and amount CHECK. `post_payment` verifies the date and balance after locking the bill. Runtime payment DML is denied. | PY, SG-05 |
| Complaint context, ownership and resolution | Row-level XOR, FKs and resolution CHECK. `file_complaint` verifies the supplied consumer path. `transition_complaint` locks and compares expected state before changing it. | CP |
| Canonical dataset price, balances and monotonic chronology | Read-only reconciliation against the intended R4 fixture. R3 tests scoped synthetic examples. | R4 and R9 |
| Trusted application actor and per-consumer visibility | Deferred to application integration. The SQL runtime is a trusted caller with schema-wide reads. The procedures verify complaint context and ownership facts. | Future application gate |
| Meter registration and retirement, consumer contact changes | V2 owner SQL is the controlled setup and assessment path. Runtime has no direct DML. Existing meter ownership and installation facts remain fixed under the approved model. | Application entry points deferred |

V2 owners can perform direct SQL for setup and assessment. Those writes can bypass guarded cross-row checks. No row CHECK can compare adjacent readings or sum a bill's other payments.
