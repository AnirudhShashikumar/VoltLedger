# R7 capture manifest for the assessed SQL queries

Prepared during R5 from the four verified MySQL 8.4.13 runs. At R7 use the canonical V2 test schema and a fresh MySQL Workbench connection for each of the two role groups. Confirm the R3 schema and R4 fingerprints before capture and verify them again afterward. [Exact SQL bundle](../../database/queries/assessed_queries.sql) · [Verified example grids](R5_TEST_RUN_1.tsv)

## Owner session for Q01–Q03

Use the V2 test migration-owner connection. Run Q01, Q02 and Q03 in that order in the same Workbench connection. Q01 opens the transaction. Q03 performs the rollback and final absence check. Keep the transaction open between the first and third screenshots. Run each mutation together with its immediately following `SET … := ROW_COUNT()` and the corresponding verification SELECT. Keep any separate execution between captures outside that mutation-and-capture pair. Use the exact SQL text from the linked modules. The disposable ID shown at R7 can differ from the R5 IDs.

| Required PNG | Exact editor SQL | Expected grid and capture focus |
| --- | --- | --- |
| `Q01_INSERT.png` | [Q01_INSERT.sql](../../database/queries/Q01_INSERT.sql), from START TRANSACTION through the inserted-row SELECT | Pre-INSERT check returns 0. Display the INSERT and its verification result with `inserted_rows = 1`, consumer ID, `VL-R5-CRUD-001`, contact phone `DEMO-R5-0100` and default `ACTIVE` status. |
| `Q02_UPDATE.png` | [Q02_UPDATE.sql](../../database/queries/Q02_UPDATE.sql), from the original-value SELECT through the updated-row SELECT | Original-value grid shows `DEMO-R5-0100`. Display the UPDATE, immediate capture and verification grid with `updated_rows = 1`, the same ID/reference and the new value `DEMO-R5-0101`. |
| `Q03_DELETE.png` | [Q03_DELETE.sql](../../database/queries/Q03_DELETE.sql), from the dependency SELECT through the final rollback check | Dependency grid shows zero meters, zero direct complaints and zero bill-linked complaints. Display the DELETE, immediate capture and verification grid with `deleted_rows = 1` and `remaining_after_delete = 0`. Ensure the final SELECT after ROLLBACK also shows 0. Retain that grid and dependency results in Workbench alongside the primary DELETE result. |

## Runtime session for Q04–Q08

Use the V2 test runtime connection. Confirm strict mode and `ONLY_FULL_GROUP_BY`. Use UTC session time and `div_precision_increment = 4`, matching R5. Run each file's full analytical SELECT including its CTEs where present. Use the expected output headers and Workbench row counts to identify each result. The reference date for Q05 is 9 December 2026 end of day Asia/Kolkata. Q06 and Q08 use November 2026.

| Required PNG | Exact editor SQL | Expected grid and capture focus |
| --- | --- | --- |
| `Q04_JOIN_BILLING.png` | [Q04_JOIN_BILLING.sql](../../database/queries/Q04_JOIN_BILLING.sql) | 72 rows. Show bill ID, consumer reference, meter, month, opening/closing kWh, consumption and billed amount. Make the two reading aliases and complete composite join keys visible. |
| `Q05_JOIN_OUTSTANDING.png` | [Q05_JOIN_OUTSTANDING.sql](../../database/queries/Q05_JOIN_OUTSTANDING.sql) | 39 rows, including 18 UNPAID and 21 PARTIALLY_PAID. Show the grouped payment source, LEFT JOIN, billed/paid/balance fields, due date and overdue label. |
| `Q06_SUBQUERY_CONSUMPTION.png` | [Q06_SUBQUERY_CONSUMPTION.sql](../../database/queries/Q06_SUBQUERY_CONSUMPTION.sql) | 11 rows. Show the scalar AVG and strict comparison and display consumption next to `november_average_kwh = 223.2504167`. |
| `Q07_SUBQUERY_COMPLAINTS.png` | [Q07_SUBQUERY_COMPLAINTS.sql](../../database/queries/Q07_SUBQUERY_COMPLAINTS.sql) | 9 consumers. Show the outer consumer alias and EXISTS predicate for both the general and bill-linked ownership paths. Keep the complete distinct result visible. |
| `Q08_GROUP_BY_HAVING.png` | [Q08_GROUP_BY_HAVING.sql](../../database/queries/Q08_GROUP_BY_HAVING.sql) | 4 consumers. Show the HAVING expression and all result rows. C004 has two billed meters totaling 554.500 kWh and C001 has two totaling 535.375 kWh. |

Keep the editor and primary result grid readable and check the visible connection, SQL and output for credentials or private context before staging. Compare each result with the [R5 execution record](R5_QUERY_EXECUTION_RESULTS.md). The four optimization displays depend on the later R6 result.
