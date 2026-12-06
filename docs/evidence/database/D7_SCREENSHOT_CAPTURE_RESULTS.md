# D7 Workbench screenshot verification

**6 December 2026** · **12 submission screenshots verified** · **One internal eligibility screenshot**

MySQL Workbench 26.10.0 executed the capture SQL against Homebrew MySQL 8.4.13 on the approved non-root `voltledger_test` connection. The user entered the password locally. The desktop bridge operated the editor and captured the full Workbench window. The bridge returned JPEG captures, which were decoded and saved as 2940 × 1846 PNGs. Each PNG was checked for pixel equality with its decoded capture. Every staged PNG opened and passed visual review for readable SQL and results. Checks confirmed the exact filenames and absence of credentials or unrelated personal data. Larger grids show representative rows and the application's full result count. [Staged screenshots](../../../submission-staging/TXX_Electricity%20Bill%20Management%20System/05_Query_Output_Screenshots/) · [Filename and SHA-256 inventory](D7_SCREENSHOT_INVENTORY.tsv) · [Capture SQL](../../../database/verification/D7_workbench_capture.sql)

## Assessed query results

| Query | Evidence verified |
| --- | --- |
| Q01 | One row inserted for `CV-D5-CRUD` with the schema's `ACTIVE` default. |
| Q02 | One phone number updated from `+1-202-555-0100` to `+1-202-555-0101` for the same consumer. |
| Q03 | One eligible row deleted and zero demo rows remaining. The internal eligibility capture shows four zero dependency counts, the guarded DELETE and the rollback. |
| Q04 | 36 billing rows with consumption, pinned tariff and billed amount, including the 350.000 kWh and INR 1,825.00 example. |
| Q05 | 20 outstanding bills with billed, paid, balance, payment status and overdue columns. The D5 ledger reconciles nine overdue bills and INR 21,932.42 outstanding. |
| Q06 | Seven November bills above the scalar cohort average of 250.125 kWh. |
| Q07 | Eight distinct consumers with currently unresolved cases, including the owner-reopened case for `CV-D4-001`. |
| Q08 | Five consumer totals above 300 kWh, including `CV-D4-001` at 340.000 kWh across two meters. |

The capture script preserves the eight canonical SQL blocks and their immediate `ROW_COUNT()` checks. Q01–Q03 ran in one session, ending with `ROLLBACK` and Workbench showing auto-commit on. The supplementary eligibility grid came from a second replay of the same transaction. Its PNG SHA-256 is `f7c2e3f6ea09ceb9c213ba20903700f125cd97db6c1c19063ba55d226f27381d`. The canonical D5 bundle SHA-256 is `6c3a9da89f7e7377cdeb478277a9b46caee3caefac3c17c604c094dc2ebfdc23`. [Eligibility grid](D7_Q03_ELIGIBILITY.png) · [D5 verified result grids](D5_TEST_RUN_1.tsv)

## O01 index results

Both phases used the original 32 payments and the same UTC interval, inclusive at `2026-11-19 18:30:00` and exclusive at `2026-11-20 18:30:00`. That interval corresponds to 20 November 2026 in Asia/Kolkata. Workbench captured the CREATE, the live `SHOW INDEX` metadata and the before and after aggregate values in one comparison grid. The two EXPLAIN screenshots were retaken with the sidebar collapsed so the estimated row counts were visible. The approved test CLI reapplied and removed the same trial index for the retake. Workbench executed both displayed EXPLAIN statements. [Canonical O01](../../../database/optimization/O01_payment_date_range.sql) · [D6 EXPLAIN ANALYZE and timing evidence](D6_OPTIMIZATION_RESULTS.md)

| Phase | Access type | Selected key | Estimated rows in D7 | Actual access rows in D6 | Payments | INR collected |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Before | `ALL` | `NULL` | 32 | 32 | 2 | 931.04 |
| After | `range` | `ix_payments_posted_at` | 2 | 2 | 2 | 931.04 |

The live comparison grid returned `MATCH`. D6 measured a 93.75% reduction in actual access rows. The canonical O01 SQL SHA-256 is `1207f3d12ccfb263395befa91d534d4a7edb7d39d235ed673b67b5af0049f418`.

## Post-capture integrity

| Check | Verified outcome in both schemas |
| --- | --- |
| D4 data | 532 rows across 13 relations. All 13 relation fingerprints matched the approved fixture. Aggregate SHA-256 `916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e`. |
| D2 structure | Metadata matched byte for byte, including 13 tables, 88 columns and 21 foreign keys. |
| Cleanup | Zero `CV-D5-CRUD` records, 32 payments and zero entries for the trial index. |
| Financial controls | INR 43,319.96 billed, INR 21,387.54 paid and INR 21,932.42 outstanding. |
| SQL session settings | Foreign key checks and autocommit enabled, with `STRICT_TRANS_TABLES` and `ONLY_FULL_GROUP_BY` present. |

Comparison used the approved non-root CLI connections after the last Workbench capture. The D4 verification output matched the preflight byte for byte. [D4 fixture baseline](D4_SEED_VERIFICATION.md) · [D2 structural baseline](D2_SCHEMA_METADATA.tsv)
