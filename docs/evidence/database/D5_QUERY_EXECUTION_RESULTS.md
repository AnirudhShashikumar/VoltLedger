# D5 assessed query execution evidence

**Verified 6 December 2026.** The final portable bundle ran twice in `voltledger_test` as `voltledger_test@localhost`, then twice in `voltledger` as `anirudh@localhost`. MySQL 8.4.13 reported strict mode, enabled FK checks and `ONLY_FULL_GROUP_BY`. The four runs produced 32 assessed successes. Supporting result grids capture before/after values, deletion eligibility and affected counts. [Actual execution checks](D5_EXECUTION_CHECKS.tsv)

| Query | Expected | Observed on all four runs |
| --- | ---: | --- |
| Q01 | 1 inserted | 1 inserted, `ACTIVE` from the schema default |
| Q02 | 1 changed | 1 changed, with identical reference, PK, name and state |
| Q03 | 1 deleted | Zero eligible-profile dependencies, 1 deleted and 0 copies before rollback |
| Q04 | 36 bills | 36 unique bill rows and INR 43,319.96 billed |
| Q05 | 20 outstanding bills | 20 unique bills, including 8 unpaid, 12 partially paid and 9 overdue |
| Q06 | 7 above average | 7 of 18 November meter-months strictly above 250.125 kWh |
| Q07 | 8 consumers | 8 unique consumers from 9 unresolved cases across the three owner branches |
| Q08 | 5 consumers | 5 consumer totals above 300 kWh, including the 340.000 kWh two-meter case |

Each analytical result matched independent computations from the live D4 snapshot, including row order, individual values and exact money. All five report grids were identical across every run. The independent MySQL ledger controls returned **INR 43,319.96 billed, INR 21,387.54 paid and INR 21,932.42 outstanding**. Q05's positive balance sum independently matched INR 21,932.42. [Test run 1](D5_TEST_RUN_1.tsv) · [Test run 2](D5_TEST_RUN_2.tsv) · [Development run 1](D5_DEV_RUN_1.tsv) · [Development run 2](D5_DEV_RUN_2.tsv)

## Fixture preservation and replay

Every run checked all 13 relation fingerprints against D4 before and after execution. The combined SHA-256 stayed `916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e`. Both databases retained 532 rows, including all 18 seed consumers, and `CV-D5-CRUD` was absent after each run. The allocated ID is engine state that legitimately advanced even though the transaction rolled back.

| Target | Run | Disposable consumer ID | Next AUTO_INCREMENT after rollback |
| --- | ---: | ---: | ---: |
| `voltledger_test` | 1 | 21 | 22 |
| `voltledger_test` | 2 | 22 | 23 |
| `voltledger` | 1 | 19 | 20 |
| `voltledger` | 2 | 20 | 21 |

In the first test attempt, the batch client handled a standalone comment between the INSERT and its `ROW_COUNT()` capture as a separate statement. The row-count capture was moved immediately after each mutation before the verified runs above. The early test and diagnosis rolled back and explain the starting test counter of 21. Development first ran the corrected bundle.

The verified bundle SHA-256 is `6c3a9da89f7e7377cdeb478277a9b46caee3caefac3c17c604c094dc2ebfdc23`. The query documentation maps all faculty SQL categories and includes the eight SQL modules. The original faculty references matched their fingerprints and `git diff --check` passed. [SQL portfolio](../../database/ASSESSED_SQL_QUERIES.md) · [Verified bundle](../../../database/queries/assessed_queries.sql) · [D7 manifest](D7_QUERY_CAPTURE_MANIFEST.md)
