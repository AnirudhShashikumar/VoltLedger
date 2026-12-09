# R4 canonical fixture verification

**10 December 2026, Asia/Kolkata. R4 complete.** Both persistent V2 schemas on MySQL 8.4.13 contain the same 300 canonical records. The academic reference is **9 December 2026 end of day Asia/Kolkata**. The approved physical model remains unchanged. [Dataset design](../database/SAMPLE_DATA_DESIGN.md)

## Access, execution and repeat-load safety

The runner reauthenticated both owners and both runtime identities, checked the effective grants and confirmed each account's own-schema scope. All four were denied access to V1 and the opposite V2 schema. Both owners matched the complete R3 metadata snapshot and had seven empty tables before load. Canonical DML ran as the appropriate owner.

1. Ran the fixture in a test transaction, independently checked all records, rolled back and confirmed the seven test tables were empty. The first rehearsal exposed a decimal-formatted zero in a SQL violation count. The verifier was corrected to accept an integral DECIMAL count. The rehearsal had rolled back before that correction.
2. Loaded the exact fixture SQL into test and verified the committed rows. A deliberate repeat load stopped at the emptiness guard with MySQL 3141. All test fingerprints matched before and after the repeat attempt.
3. Loaded the identical SQL bytes into development after test passed. Verified exact metadata parity and repeated the same duplicate-load refusal and fingerprint check. Test, development and rehearsal all matched. The seed's SHA-256 is `c1394c5d400c66efd1d6b5d0a501cd2ddb05cb4d8809888441f7c086aa2b1436`.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 v2/database/seeds/verify_demo_data.py /tmp/voltledger-r4-check
```

The command above is verification-only for populated schemas. The verified empty-target install used the same runner with `--load`. The SQL fixture itself requires no host-side generation at replay time. It uses the R3 read-only schedule validator, explicit historical records and a single transaction. [SQL seed](../../database/seeds/001_demo_data.sql) · [Access](R4_ACCESS_AND_SCHEMA.tsv) · [Load and repeat evidence](R4_LOAD_AND_REPLAY.tsv)

## Loaded records and integrity

| Relation | Rows in each committed schema |
| --- | ---: |
| consumer | 18 |
| meter | 24 |
| meter_reading | 96 |
| tariff | 16 |
| bill | 72 |
| payment | 54 |
| complaint | 20 |
| **Total** | **300** |

Each of the three snapshots passed **126 assertions with zero violations**, or **378 executions** across the rehearsal, committed test and committed development snapshots. The count per snapshot comprises 36 SQL integrity checks, 7 actual relation-count reconciliations, 72 complete bill comparisons, 10 independent dataset checks and 1 complete financial rollup comparison. Before/after repeat-load checks and protected-schema checks are kept in separate evidence. All snapshots shared combined fixture SHA-256 `449c1384bc8c29ec85a57a6114e5d190e82cd0881f0075fbeea77ba86f744114`.

September through November 2026 each has 24 bills, with four observation boundaries from 1 September through 1 December. Exact Decimal repricing matched every stored bill and 288 individual slab calculations per snapshot. The zero-usage charge was INR 0.00 and the baseline 350 kWh charge was INR 1,725.00. No monetary differences were observed. The fourth schedule, effective 1 January 2027, was added after the three billed schedules. All 72 bill-to-tariff selections were the same before and after the append in each load.

[Executed assertions](R4_DATASET_ASSERTIONS.tsv) · [Bill-by-bill comparison](R4_BILLING_COMPARISON.tsv) · [Slab comparison](R4_SLAB_COMPARISON.tsv) · [Per-table fingerprints](R4_FIXTURE_FINGERPRINTS.tsv) · [Before/after tariff assignments](R4_HISTORICAL_TARIFF.tsv)

## Financial reconciliation

| Metric | Observed in each committed schema |
| --- | ---: |
| Total consumption | 14,990.128 kWh |
| Posted bill amount | INR 71,812.43 |
| Payments received | INR 44,104.63 |
| Outstanding amount | INR 27,707.80 |
| Collection efficiency | 61.4164% |
| Fully settled positive-value bills | 27 |
| Partially paid bills | 21 |
| Unpaid positive-value bills | 18 |
| Zero-value bills, whose derived status is PAID | 6 |
| Overdue bills with an outstanding balance | 30 |
| Bills receiving multiple payments | 6 |
| On-time payments | 44 |
| Late payments | 10 |

The four accounting categories are mutually exclusive and sum to 72. The derived PAID category combines 27 settled positive-value bills and 6 zero-value bills. Exactly **INR 71,812.43 = INR 44,104.63 + INR 27,707.80**. Complaints comprise 6 OPEN, 6 IN_PROGRESS and 8 RESOLVED, with 10 general and 10 bill-linked cases. Four consumers have multiple complaints and four have none. [Independent and MySQL financial totals](R4_FINANCIAL_RECONCILIATION.tsv) · [Scenario counts](R4_EXPECTED_QUERY_RESULTS.md)

## Preservation and handoff

The R4 metadata snapshots match R3 in both schemas. No table or index was added, and the R2 PDFs retain their verified hashes. Read-only pre- and post-load checks matched the D2 metadata and all D9 fixture fingerprints for `voltledger`, `voltledger_test` and `voltledger_replay`. All 16 V1 package files and the original ZIP were preserved. [V1 before](R4_V1_BEFORE.tsv) · [V1 after](R4_V1_AFTER.tsv) · [R3 physical baseline](../database/PHYSICAL_SCHEMA_VERIFICATION.md)

R5 has validated expected datasets for its assessed queries, including the reserved absent CRUD reference. R6 has a selective one-receipt date range. Assessed SQL and actual optimizer selection are later gates. R9 still owes the exact consolidated replay. R4 has no active data blocker. [R5 expectations and R6 date range](R4_EXPECTED_QUERY_RESULTS.md) · [Faculty traceability](../REQUIREMENTS_TRACEABILITY.md)
