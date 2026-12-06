# D6 payment-date index analysis

O01 reconciles successful electricity collections for **20 November 2026 in Asia/Kolkata**. It returns the number of postings and their total INR value. The half-open UTC interval starts on 19 November at `18:30:00` and ends on 20 November at `18:30:00`. The query compares the stored `posted_at` directly with both bounds. It stays separate from Q01–Q08. [Canonical O01 SQL](../../database/optimization/O01_payment_date_range.sql)

## Existing index inventory

| Index | Ordered fields | Role |
| --- | --- | --- |
| `PRIMARY` | `payment_id` | Clustered primary key |
| `uq_payments_ref` | `payment_ref` | Unique posting reference |
| `uq_payments_receipt` | `receipt_ref` | Unique receipt reference |
| `uq_payments_actor_token` | `initiator_account_id`, `request_token` | Account-scoped idempotency key and support for the initiator FK |
| `ix_payments_bill_posted` | `bill_id`, `posted_at` | Bill history and support for the bill FK |

`SHOW INDEX` and `INFORMATION_SCHEMA.STATISTICS` confirmed there was no date-leading index. The trial index, `ix_payments_posted_at (posted_at)`, serves global time windows. The bill-leading key serves per-bill history and remains in place. One timestamp column is enough to locate the range. `SUM(posted_inr)` still reads matched rows for their amounts, so this is a non-covering access path. [Before inventory](../evidence/database/D6_O01_BEFORE.txt) · [MySQL multiple-column indexes](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html)

## Viva points

- **What an index does.** InnoDB keeps B-tree keys in sorted order. A date-leading key lets the optimizer seek to the lower bound and stop at the exclusive upper bound. With two qualifying postings out of 32, this limited the measured access iterator to two rows. [MySQL index types](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html) · [Range optimization](https://dev.mysql.com/doc/refman/8.4/en/range-optimization.html)
- **How to read the plan.** `EXPLAIN` reports the optimizer's chosen access path. `ALL` is a full table scan and `range` visits a bounded index interval. `possible_keys` lists indexes that could support the plan. `key` identifies the index actually selected. O01 showed `ALL` with a NULL key before DDL and `range` with `ix_payments_posted_at` afterward. [MySQL EXPLAIN output](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html)
- **Estimates and observations.** Traditional `rows` and `filtered` are optimizer estimates. `EXPLAIN ANALYZE` runs the statement and reports the observed rows, loops and timing for each iterator. Here the access iterator emitted 32 rows before and two after, once per query. Both aggregates still returned two payments and INR 931.04. [Observed comparison](../evidence/database/D6_OPTIMIZATION_RESULTS.md) · [MySQL EXPLAIN ANALYZE](https://dev.mysql.com/doc/refman/8.4/en/explain.html)
- **When a scan can win.** A small cached table or a broad date range may be cheaper to scan than using a secondary tree and fetching many base rows. The recorded local iterator timing is specific to this query, fixture and warm runs.
- **Cost and correctness.** A secondary B-tree consumes pages and adds work on INSERT, DELETE and changes to indexed values. Keep integrity-supporting indexes and avoid redundant access paths. The experiment held the query, parameters and 532-row dataset fixed and independently reconciled the result before and after the index.

## Index decision and replay

Keep `ix_payments_posted_at` as an academic experiment. The range plan was demonstrated on the original fixture. A permanent index decision needs measured application traffic and write cost. The experimental index was removed from `voltledger_test` after capture and neither the initial migration nor the development schema was changed. There is no application index migration in D6.

To repeat in the authorized test target, use the runner below. It refreshes statistics with `ANALYZE TABLE payments` in both phases, captures the three EXPLAIN formats, checks that only the candidate key was added and drops it in cleanup. DDL commits independently of fixture transactions. For D9, retain O01 as a separate experimental block using the supplied CREATE and DROP statements and explicitly select an authorized isolated target. Keep DDL for this proof separate from the standard application migration chain. [Test CREATE](../../database/optimization/O01_create_test_index.sql) · [Test cleanup](../../database/optimization/O01_drop_test_index.sql) · [Inventory SQL](../../database/verification/verify_optimization.sql) · [MySQL ANALYZE TABLE](https://dev.mysql.com/doc/refman/8.4/en/analyze-table.html)

```sh
python3 database/optimization/run_o01.py
```

Use `--record` to replace the evidence deliberately with a fresh observed run. The four Workbench captures remain scheduled for D7. [D7 manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md)
