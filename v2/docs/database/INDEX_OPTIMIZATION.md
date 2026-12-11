# O01 payment-date index optimization

Finance staff can reconcile collections for a local business day without reading the complete receipt ledger. The measured day was **19 November 2026 in Asia/Kolkata**. `payment.posted_at` stores UTC values as `DATETIME(6)`. The inclusive start and exclusive end represent the two local midnights. With an exclusive upper bound, the query includes fractional seconds through the end of the day and adjacent reporting windows do not overlap.

```sql
SELECT COUNT(*) AS payment_count,
       SUM(amount_inr) AS total_collected_inr
FROM payment
WHERE posted_at >= TIMESTAMP '2026-11-18 18:30:00'
  AND posted_at <  TIMESTAMP '2026-11-19 18:30:00';
```

Comparing the stored column directly with typed bounds lets a B-tree seek to the first eligible key and stop at the upper bound. Wrapping the column in a function, such as `DATE(posted_at + INTERVAL 330 MINUTE)`, can prevent a direct range search on an ordinary index over `posted_at`. The query puts the local-time conversion into the bounds and sums the exact `DECIMAL` amount. [Exact query](../../database/optimization/O01_payment_date_range.sql) · [MySQL range optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)

```sql
CREATE INDEX ix_payment_posted_at ON payment (posted_at);
```

## Observed comparison

| Measurement | Baseline | With the trial index |
| --- | --- | --- |
| Traditional access type | `ALL` | `range` |
| Possible and selected key | `NULL` and `NULL` | `ix_payment_posted_at` for both |
| Key length | `NULL` | 8 bytes |
| Estimated access rows | 54 | 1 |
| Estimated `filtered` | 11.11% | 100.00% |
| Actual access rows and loops | 54 × 1 | 1 × 1 |
| Access iterator time to first and last row | 0.0109–0.0218 ms | 0.00658–0.00762 ms |
| Traditional `Extra` | `Using where` | `Using index condition` |
| Result | 1 payment, INR 3,024.83 | 1 payment, INR 3,024.83 |

With the original indexes on payment ID, receipt reference and bill ID, the `EXPLAIN ANALYZE` tree showed a table scan that emitted all **54** records. The date filter returned **one** matching payment and the aggregate emitted **one** summary row. With the new index, MySQL selected a range scan naturally. The access iterator emitted **one** row in a single loop and the aggregate returned the same receipt count and exact total. The **98.15% reduction** measures rows emitted by the access iterator. Both phases matched `VL-R4-R021`, posted at `2026-11-19 06:43:00.000000` UTC, against the separately filtered fixture snapshot. [Before plan](../evidence/R6_O01_BEFORE.txt) · [After plan](../evidence/R6_O01_AFTER.txt) · [MySQL EXPLAIN output](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html)

## Timing and index cost

One local MySQL session ran both phases with the same SQL and settings. Each phase refreshed payment statistics, ran three warm-ups and timed nine `EXPLAIN ANALYZE` executions. The median server time to emit the aggregate row went from **0.0164 ms** to **0.00392 ms**, an observed reduction of **76.10%** and a before-to-after ratio of **4.18×**. Measured samples spanned 0.0132–0.0203 ms before and 0.00371–0.0118 ms after. These sub-millisecond, instrumented timings on a warm 54-row fixture exclude client and application latency. The observed access path and row counts provide the stronger evidence. [Timing samples](../evidence/R6_O01_TIMINGS.tsv) · [MySQL EXPLAIN ANALYZE](https://dev.mysql.com/doc/refman/8.4/en/explain.html)

InnoDB stores and maintains a separate B-tree for this index, including the primary-key value in each secondary entry. Inserts, deletes and changes to indexed values incur additional maintenance. This key contains `posted_at` and the primary key, so retrieving `amount_inr` still requires the table record. A permanent index decision would depend on the frequency and selectivity of collection reports and the payment write workload. [MySQL index optimization](https://dev.mysql.com/doc/refman/8.4/en/optimization-indexes.html) · [InnoDB secondary indexes](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html)

## Cleanup and viva

```sql
DROP INDEX ix_payment_posted_at ON payment;
```

`CREATE INDEX` and `DROP INDEX` cause implicit commits in MySQL. Run them outside the assessed CRUD transaction. Removal used the explicit `DROP INDEX`, and the catalog then matched all original 17 indexes, including 13 unique indexes. [Cleanup output](../evidence/R6_O01_CLEANUP.txt) · [MySQL implicit commits](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html)

For the viva, explain that the database initially examined all 54 receipts to find the one in the selected day. The timestamp index put receipts in date order, so MySQL located that interval directly. The matching receipt and exact sum stayed the same. The temporary index was removed after the comparison.
