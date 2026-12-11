# R7 capture manifest for assessed SQL and index optimization

The R5 and R6 executions supply the expected results. All 12 screenshots were captured and verified on the dedicated MySQL Workbench connection **VoltLedger R7 Test** with the V2 test owner. The R3 schema and R4 fingerprints matched before and after. [Exact SQL bundle](../../database/queries/assessed_queries.sql) · [R7 screenshot verification](R7_SCREENSHOT_VERIFICATION.md)

## Owner session for Q01–Q03

Use the V2 test migration-owner connection. Run Q01, Q02 and Q03 in that order in the same Workbench connection. Q01 opens the transaction. Q03 performs the rollback and final absence check. Keep the transaction open between the first and third screenshots. Run each mutation together with its immediately following `SET … := ROW_COUNT()` and the corresponding verification SELECT. Keep any separate execution between captures outside that mutation-and-capture pair. Use the exact SQL text from the linked modules. The disposable ID shown at R7 can differ from the R5 IDs.

| Required PNG | Exact editor SQL | Expected grid and capture focus |
| --- | --- | --- |
| `Q01_INSERT.png` | [Q01_INSERT.sql](../../database/queries/Q01_INSERT.sql), from START TRANSACTION through the inserted-row SELECT | Pre-INSERT check returns 0. Display the INSERT and its verification result with `inserted_rows = 1`, consumer ID, `VL-R5-CRUD-001`, contact phone `DEMO-R5-0100` and default `ACTIVE` status. |
| `Q02_UPDATE.png` | [Q02_UPDATE.sql](../../database/queries/Q02_UPDATE.sql), from the original-value SELECT through the updated-row SELECT | Original-value grid shows `DEMO-R5-0100`. Display the UPDATE, immediate capture and verification grid with `updated_rows = 1`, the same ID/reference and the new value `DEMO-R5-0101`. |
| `Q03_DELETE.png` | [Q03_DELETE.sql](../../database/queries/Q03_DELETE.sql), from the dependency SELECT through the final rollback check | Dependency grid shows zero meters, zero direct complaints and zero bill-linked complaints. Display the DELETE, immediate capture and verification grid with `deleted_rows = 1` and `remaining_after_delete = 0`. Ensure the final SELECT after ROLLBACK also shows 0. Retain that grid and dependency results in Workbench alongside the primary DELETE result. |

## Read-only queries Q04–Q08

After the CRUD rollback, use the same approved V2 test-owner connection for the Workbench SELECTs. Confirm strict mode and `ONLY_FULL_GROUP_BY`. Use UTC session time and `div_precision_increment = 4`, matching R5. Run each file's full analytical SELECT including its CTEs where present. Use the expected output headers and Workbench row counts to identify each result. The reference date for Q05 is 9 December 2026 end of day Asia/Kolkata. Q06 and Q08 use November 2026.

| Required PNG | Exact editor SQL | Expected grid and capture focus |
| --- | --- | --- |
| `Q04_JOIN_BILLING.png` | [Q04_JOIN_BILLING.sql](../../database/queries/Q04_JOIN_BILLING.sql) | 72 rows. Show bill ID, consumer reference, meter, month, opening/closing kWh, consumption and billed amount. Make the two reading aliases and complete composite join keys visible. |
| `Q05_JOIN_OUTSTANDING.png` | [Q05_JOIN_OUTSTANDING.sql](../../database/queries/Q05_JOIN_OUTSTANDING.sql) | 39 rows, including 18 UNPAID and 21 PARTIALLY_PAID. Show the grouped payment source, LEFT JOIN, billed/paid/balance fields, due date and overdue label. |
| `Q06_SUBQUERY_CONSUMPTION.png` | [Q06_SUBQUERY_CONSUMPTION.sql](../../database/queries/Q06_SUBQUERY_CONSUMPTION.sql) | 11 rows. Show the scalar AVG and strict comparison and display consumption next to `november_average_kwh = 223.2504167`. |
| `Q07_SUBQUERY_COMPLAINTS.png` | [Q07_SUBQUERY_COMPLAINTS.sql](../../database/queries/Q07_SUBQUERY_COMPLAINTS.sql) | 9 consumers. Show the outer consumer alias and EXISTS predicate for both the general and bill-linked ownership paths. Keep the complete distinct result visible. |
| `Q08_GROUP_BY_HAVING.png` | [Q08_GROUP_BY_HAVING.sql](../../database/queries/Q08_GROUP_BY_HAVING.sql) | 4 consumers. Show the HAVING expression and all result rows. C004 has two billed meters totaling 554.500 kWh and C001 has two totaling 535.375 kWh. |

Keep the editor and primary result grid readable and check the visible connection, SQL and output for credentials or private context before staging. Compare each result with the [R5 execution record](R5_QUERY_EXECUTION_RESULTS.md).

## Owner session for the O01 index comparison

After Q08 and the earlier CRUD rollback, use the dedicated V2 **test** migration-owner connection with autocommit on. Verify `DATABASE()` reports `voltledger_v2_test`, the test owner retains the exact `INDEX` grant and `ix_payment_posted_at` is absent. Set `time_zone` to `'+00:00'` and `information_schema_stats_expiry` to `0`. Run `ANALYZE NO_WRITE_TO_BINLOG TABLE payment;` before the traditional EXPLAIN in each phase. Use the exact O01 SELECT and its fixed UTC half-open range for 19 November 2026 in Asia/Kolkata. [O01 SQL](../../database/optimization/O01_payment_date_range.sql) · [R6 actual evidence](R6_OPTIMIZATION_RESULTS.md)

| Order and required PNG | Exact SQL and expected Workbench evidence |
| --- | --- |
| 1. `O01_01_EXPLAIN_BEFORE.png` | Prefix the [O01 SELECT](../../database/optimization/O01_payment_date_range.sql) with `EXPLAIN FORMAT=TRADITIONAL`. Show the complete query and grid with `type = ALL`, `possible_keys = NULL`, `key = NULL`, `key_len = NULL`, `rows = 54`, `filtered = 11.11` and `Using where`. Execute the unchanged SELECT and save the before values with the query below before creating the index. |
| 2. `O01_02_CREATE_INDEX.png` | Run [CREATE INDEX](../../database/optimization/O01_create_test_index.sql) and the metadata SELECT below. The capture shows the successful index's metadata with `non_unique = 1`, `column_order = 1`, `column_name = posted_at`, `index_type = BTREE` and `is_visible = YES`. The separate Output tab verifies CREATE succeeded. |
| 3. `O01_03_EXPLAIN_AFTER.png` | Apply the same `EXPLAIN FORMAT=TRADITIONAL` prefix to the identical [O01 SELECT](../../database/optimization/O01_payment_date_range.sql) after the second statistics refresh. Show `type = range`, both key columns set to `ix_payment_posted_at`, `key_len = 8`, `rows = 1`, `filtered = 100.00` and `Using index condition`. Execute the unchanged SELECT and save the after values below while the index is present. |
| 4. `O01_04_RESULT_COMPARISON.png` | Run the comparison SELECT below with the values populated by both actual phases in this connection. Show one before payment and one after payment, both INR 3,024.83, matching receipt `VL-R4-R021` and `exact_match = true` in Workbench. |

Run this capture helper **before CREATE INDEX** in the same connection.

```sql
SELECT day_totals.payment_count, day_totals.total_collected_inr
INTO @o01_before_count, @o01_before_inr
FROM (
    SELECT COUNT(*) AS payment_count,
           SUM(amount_inr) AS total_collected_inr
    FROM payment
    WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
      AND posted_at <  TIMESTAMP '2026-11-19 18:30:00'
) AS day_totals;

SET @o01_before_receipt := NULL;
SELECT receipt_ref INTO @o01_before_receipt
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
```

Run the metadata SELECT **immediately after CREATE INDEX**.

```sql
SELECT DATABASE() AS active_schema, INDEX_NAME AS index_name,
       COLUMN_NAME AS column_name, SEQ_IN_INDEX AS column_order,
       NON_UNIQUE AS non_unique, INDEX_TYPE AS index_type, IS_VISIBLE AS is_visible
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payment'
  AND INDEX_NAME = 'ix_payment_posted_at';
```

Run this capture helper and comparison **after the indexed EXPLAIN and before DROP INDEX**.

```sql
SELECT day_totals.payment_count, day_totals.total_collected_inr
INTO @o01_after_count, @o01_after_inr
FROM (
    SELECT COUNT(*) AS payment_count,
           SUM(amount_inr) AS total_collected_inr
    FROM payment
    WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
      AND posted_at <  TIMESTAMP '2026-11-19 18:30:00'
) AS day_totals;

SET @o01_after_receipt := NULL;
SELECT receipt_ref INTO @o01_after_receipt
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';

SELECT @o01_before_count AS before_payment_count,
       CAST(@o01_before_inr AS DECIMAL(30,2)) AS before_total_inr,
       @o01_after_count AS after_payment_count,
       CAST(@o01_after_inr AS DECIMAL(30,2)) AS after_total_inr,
       CASE WHEN @o01_before_receipt = @o01_after_receipt
            THEN @o01_before_receipt END AS matching_receipt,
       (@o01_before_count = @o01_after_count
        AND CAST(@o01_before_inr AS DECIMAL(30,2)) = CAST(@o01_after_inr AS DECIMAL(30,2))
        AND @o01_before_receipt = @o01_after_receipt) AS exact_match;
```

For supplemental validation, prefix the identical O01 query with `EXPLAIN ANALYZE` in each phase. R6 observed a 54-row table-scan iterator and a 1-row index-range iterator, each with one loop. Traditional EXPLAIN estimates can vary with statistics. Record the actual capture if it differs and compare the plan with R6. Use the [cleanup statement](../../database/optimization/O01_drop_test_index.sql) after the fourth capture or after a failed indexed-phase capture. Check the trial index is absent, the test catalog again has 17 indexes including 13 unique, and the R4 fingerprints and financial totals still match. The DDL commits implicitly. [R7 cleanup observations](R7_WORKBENCH_CHECKS.tsv) · [R7 fixture checks](R7_FIXTURE_PRESERVATION.tsv)
