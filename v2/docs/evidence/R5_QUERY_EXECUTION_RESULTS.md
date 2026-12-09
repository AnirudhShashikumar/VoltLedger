# R5 assessed query execution and verification

**10 December 2026, Asia/Kolkata. R5 complete.** MySQL 8.4.13 executed two complete portfolios on `voltledger_v2_test` before two identical portfolios on `voltledger_v2`. All 32 assessed executions passed. The owner ran Q01–Q03 in one rollback transaction per run. The runtime account ran Q04–Q08 in one consistent read-only transaction per run. The verified sessions used strict SQL, `ONLY_FULL_GROUP_BY`, active FK and unique checks, UTC and a division precision increment of four. [Execution checks](R5_EXECUTION_CHECKS.tsv)

## Verified outcomes

| Query and concept | Actual result in every run |
| --- | --- |
| Q01 INSERT and DEFAULT | The demonstration reference was initially absent. One consumer was inserted and the default status was ACTIVE. |
| Q02 keyed UPDATE | One row changed from DEMO-R5-0100 to DEMO-R5-0101. The original and new value were both verified. |
| Q03 guarded DELETE and ROLLBACK | Zero meter, direct complaint and bill complaint dependencies. One row deleted. Zero copies after deletion and after rollback. |
| Q04 INNER JOIN bill detail | 72 unique bill rows. Total usage was 14,990.128 kWh and total billed was INR 71,812.43. |
| Q05 LEFT JOIN and preaggregated totals | 39 outstanding bills, including 18 unpaid positive-value and 21 partially paid. Of these, 30 were overdue. |
| Q06 scalar AVG subquery | 11 of 24 November bills exceeded the mean. Total November usage was 5,358.010 kWh and the MySQL mean was 223.2504167 kWh. |
| Q07 correlated EXISTS | Nine unique consumers. Six qualified through general complaints and six through bill-linked complaints, with three consumers qualifying through both. |
| Q08 GROUP BY and HAVING | Four November consumer totals exceeded 500 kWh. C001 and C004 qualified only after combining both meters. |

Q05's included subset reconciles exactly as **INR 37,405.27 billed − INR 9,697.47 paid = INR 27,707.80 outstanding**. The entire R4 ledger independently remains **INR 71,812.43 billed − INR 44,104.63 paid = INR 27,707.80 outstanding**. The cutoff is exclusive at 9 December 2026 18:30:00 UTC, which is midnight at the end of the fixed Asia/Kolkata reference date.

Q07's direct branch returned consumer IDs 1, 3, 7, 9, 14 and 18. The bill-linked branch returned IDs 1, 5, 7, 9, 10 and 13. The independent snapshot analysis resolved each bill through its meter owner. Q08 matched C009 at 756.735 kWh, C013 at 645.125, C004 at 554.500 and C001 at 535.375. The two-meter splits are **228.375 + 326.125** for C004 and **275.250 + 260.125** for C001.

## Independent result comparison

The verifier exported the live canonical rows and built expected grids with Python key lookups, Decimal arithmetic and set operations. It joined each opening and closing reading by the full composite key, grouped payments before constructing balances, used an exact rational comparison for above-average membership, and resolved complaint ownership through both paths. Every output row and column, order, membership and affected-row count matched. The analytical grids were identical across all four runs. The comparison file contains **540 analytical rows and 28 CRUD/support rows**, with zero differences. [Independent comparison](R5_INDEPENDENT_QUERY_COMPARISON.tsv)

[Test run 1](R5_TEST_RUN_1.tsv) · [Test run 2](R5_TEST_RUN_2.tsv) · [Development run 1](R5_DEV_RUN_1.tsv) · [Development run 2](R5_DEV_RUN_2.tsv)

## Preservation and engine state

Every run compared the before-and-after R4 fingerprints for all seven tables and the R3 physical metadata. The canonical row count remained 300, the financial reconciliation remained unchanged and the reserved demo reference stayed absent after rollback. The schema still has 7 InnoDB tables, 42 columns, 7 PKs, 6 AKs, 8 FKs, 23 enforced CHECKs and 17 indexes, including 13 unique indexes. The combined canonical fixture SHA-256 remained `449c1384bc8c29ec85a57a6114e5d190e82cd0881f0075fbeea77ba86f744114`. The R3 physical metadata SHA-256 remained `00487ff4c5c6f73579c697269077c9daf48e660833e24e9f731a3cc3191adf22`. [Canonical preservation](R5_FIXTURE_PRESERVATION.tsv)

| Schema run | Next consumer ID before | Disposable ID | Next consumer ID after |
| --- | ---: | ---: | ---: |
| Test 1 | 910004 | 910004 | 910005 |
| Test 2 | 910005 | 910005 | 910006 |
| Development 1 | 19 | 19 | 20 |
| Development 2 | 20 | 20 | 21 |

The engine counter advanced by one in each run. The previously recorded R3 test cases explain the higher test counter. InnoDB does not reuse the allocated value on rollback. The physical definition and all canonical row fingerprints remained identical. [MySQL InnoDB AUTO_INCREMENT](https://dev.mysql.com/doc/refman/8.4/en/innodb-auto-increment-handling.html)

The read-only V1 verification matched before and after R5 for the three original schemas, including all 13 table fingerprints and the recorded D2 metadata. The 16 original V1 submission files and original ZIP match their preserved checksums. The two staged V2 R2 PDFs also match their verified hashes. [V1 before](R5_V1_BEFORE.tsv) · [V1 after](R5_V1_AFTER.tsv)

## Implementation and handoff

The reviewed INSERT uses a separate absence SELECT and an ordinary unique-key INSERT. In the draft, reading the INSERT target through a self-referential subquery would have conflicted with MySQL's INSERT SELECT restriction. This was corrected before execution. All three ROW_COUNT captures immediately follow their mutation in the verified modules. [MySQL INSERT SELECT rules](https://dev.mysql.com/doc/refman/8.4/en/insert-select.html) · [MySQL ROW_COUNT](https://dev.mysql.com/doc/refman/8.4/en/information-functions.html)

Reproduce the verified sequence with the existing V2 login paths and stop-on-error behavior.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 v2/database/verification/verify_assessed_queries.py /tmp/voltledger-r5
```

The bundle SHA-256 is `089603e218e3440cf2e75f9ce9a8a7f76734d2d0e438b1df5b970145e1daaf68`. The runner validates the exact concatenation before executing it. The next milestone can use **19 November 2026 Asia/Kolkata**, or UTC range **[2026-11-18 18:30:00, 2026-11-19 18:30:00)**. Its expected result remains one receipt, `VL-R4-R021`, out of 54 payments. The payment table fingerprint and all 17 index definitions match R4/R3. Actual query plans remain an R6 deliverable.

`git diff --check` passed. The new files also passed direct whitespace and local-link checks. The eight SQL excerpts in the query guide match the eight executable modules, and the screenshot manifest uses the eight faculty-facing filenames. Workbench capture remains an R7 deliverable.

| Area | Files added or updated |
| --- | --- |
| Assessed SQL | [Bundle and eight modules](../../database/queries/) and [execution verifier](../../database/verification/verify_assessed_queries.py) |
| Academic material | [Complete query guide with SQL](../database/ASSESSED_SQL_QUERIES.md) and [R7 capture manifest](R7_QUERY_CAPTURE_MANIFEST.md) |
| Evidence | Four raw execution grids, execution checks, independent row comparison, V2 fingerprint snapshots and V1 before/after snapshots under [evidence](./) |
| Tracking | [V2 readme](../../README.md), [master plan](../MASTER_PLAN.md), [faculty crosswalk](../REQUIREMENTS_TRACEABILITY.md), [workspace status](../../../docs/planning/PROJECT_STATUS.md), [decision log](../../../docs/planning/DECISION_LOG.md) |
