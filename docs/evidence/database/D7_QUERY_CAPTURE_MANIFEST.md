# D7 Workbench capture manifest

All 12 required captures are **staged and visually verified**. D5 verified the SQL through the MySQL client and recorded the baseline for comparison. The canonical bundle SHA-256 is `6c3a9da89f7e7377cdeb478277a9b46caee3caefac3c17c604c094dc2ebfdc23`. [Screenshot inventory](D7_SCREENSHOT_INVENTORY.tsv) · [D7 results](D7_SCREENSHOT_CAPTURE_RESULTS.md) · [Workbench capture SQL](../../../database/verification/D7_workbench_capture.sql) · [Canonical SQL and module links](../../database/ASSESSED_SQL_QUERIES.md) · [Actual D5 result grids](D5_TEST_RUN_1.tsv)

| Query | Required filename | Capture and validation |
| --- | --- | --- |
| Q01 | `Q01_INSERT.png` | Show the INSERT Action Output and result grid with `inserted_rows = 1`, `CV-D5-CRUD` and `ACTIVE`. |
| Q02 | `Q02_UPDATE.png` | Show the UPDATE Action Output and final grid with `updated_rows = 1` and both phone values. |
| Q03 | `Q03_DELETE.png` | Show the guarded DELETE, `deleted_rows = 1` and `remaining_demo_rows = 0`. The [internal eligibility capture](D7_Q03_ELIGIBILITY.png) shows zero in all four dependency counts and the rollback. |
| Q04 | `Q04_JOIN_BILLING.png` | Show both pinned inputs, consumption, tariff and billed amount with readable headers. Verify 36 rows and the October INR 1,825.00 example. |
| Q05 | `Q05_JOIN_OUTSTANDING.png` | Show paid and outstanding values, derived status and overdue. Verify 20 rows, nine overdue and total outstanding of INR 21,932.42. |
| Q06 | `Q06_SUBQUERY_CONSUMPTION.png` | Show seven November rows, the descending usage order and cohort average of 250.125 kWh. |
| Q07 | `Q07_SUBQUERY_COMPLAINTS.png` | Verify eight distinct consumer references, including `CV-D4-001` with an owner-reopened case. |
| Q08 | `Q08_GROUP_BY_HAVING.png` | Verify five rows above 300 kWh and show `CV-D4-001` at 340.000 kWh across two meters. |

Use the approved isolated capture schema and a dedicated Workbench connection. Match the D4 fingerprint and check that `CV-D5-CRUD` is absent before the session. Run Q01–Q03 in order on that connection, including the rollback at the end of Q03. The generated consumer ID may differ from the CLI evidence. Keep the D5 query text, October/November filter, November 300 kWh threshold and **6 December 2026 noon Asia/Kolkata** cutoff (`06:30 UTC`). For larger result grids, show representative rows and the total row count in genuine Workbench output. Record the observed schema, bundle hash and visible results with each D7 capture. [Workbench evidence protocol](../../planning/SUBMISSION_EVIDENCE_PLAN.md)

## O01 supplementary captures

Capture these after Q08. O01 uses the original 32-payment D4 fixture in `voltledger_test`. The fixed UTC interval is `2026-11-19 18:30:00` inclusive through `2026-11-20 18:30:00` exclusive. Record the selected schema and the canonical O01 statement hash `1207f3d12ccfb263395befa91d534d4a7edb7d39d235ed673b67b5af0049f418`. [O01 statement](../../../database/optimization/O01_payment_date_range.sql) · [D6 comparison and raw plans](D6_OPTIMIZATION_RESULTS.md)

| Step | Required filename | Actual evidence to capture in D7 |
| --- | --- | --- |
| O01 before | `O01_01_EXPLAIN_BEFORE.png` | Confirm the candidate is absent, refresh table statistics and capture traditional EXPLAIN with `ALL`, NULL selected key and 32 estimated rows. |
| O01 create | `O01_02_CREATE_INDEX.png` | Execute CREATE on the isolated test table. Show the statement and successful Action Output or the visible `posted_at` entry in SHOW INDEX. |
| O01 after | `O01_03_EXPLAIN_AFTER.png` | Refresh statistics and capture traditional EXPLAIN with `range`, selected `ix_payments_posted_at` and two estimated rows. |
| O01 parity | `O01_04_RESULT_COMPARISON.png` | Preserve the genuine before and after result grids. Both must show `payment_count = 2` and `revenue_inr = 931.04`. |

Run only the supplied O01 index CREATE and cleanup in `voltledger_test`. Drop the experimental index after the four captures, then verify the D2 metadata and D4 fingerprint again. [Create SQL](../../../database/optimization/O01_create_test_index.sql) · [Cleanup SQL](../../../database/optimization/O01_drop_test_index.sql)
