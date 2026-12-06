# D6 observed index and EXPLAIN results

**Verified 6 December 2026.** MySQL 8.4.13 ran O01 on `voltledger_test` using `voltledger_test@localhost`. Both phases used the original D4 data and the same date interval, from 19 November 2026 at `18:30:00` UTC up to 20 November at `18:30:00` UTC. This is the 20 November collections day in Asia/Kolkata. Two of the 32 payments qualified, for **6.25% selectivity**. The academic fixture was sufficient for natural index use, so a separate scalability benchmark was unnecessary. [O01 SQL](../../../database/optimization/O01_payment_date_range.sql) · [Execution controls](D6_O01_EXECUTION.tsv)

| Metric | Before CREATE INDEX | After CREATE INDEX |
| --- | --- | --- |
| Access type | `ALL` | `range` |
| `possible_keys` | `NULL` | `ix_payments_posted_at` |
| Selected `key` | `NULL` | `ix_payments_posted_at` |
| `key_len` | `NULL` | 8 bytes |
| Estimated access rows | 32 | 2 |
| Estimated `filtered` | 11.11% | 100.00% |
| Actual access-iterator rows × loops | 32 × 1 | 2 × 1 |
| `Extra` | `Using where` | `Using index condition` |
| Server aggregate iterator median time | 0.0302 ms | 0.0129 ms |
| Payment count and revenue | 2, INR 931.04 | 2, INR 931.04 |

The candidate added a visible, non-unique B-tree on `posted_at`. It was naturally selected without optimizer hints. The physical access iterator emitted 30 fewer rows, a **93.75% reduction**. That percentage describes this iterator measurement. The unchanged count and sum matched an independent exact-decimal calculation on the pinned snapshot. Traditional EXPLAIN, JSON and the actual iterator tree are preserved for both phases. [Before plans and result](D6_O01_BEFORE.txt) · [After plans and result](D6_O01_AFTER.txt)

## Timing method and limits

`ANALYZE TABLE payments` returned `OK` before each plan comparison. Each phase used three warm-ups and nine measured `EXPLAIN ANALYZE` executions in one client session. The metric is server-reported time to emit the aggregate row. Measured values ranged from 0.0297 to 0.0416 ms before and 0.0126 to 0.0133 ms after. These are local, instrumented, warm-session timings. Client elapsed time and application latency were outside the measurement. The selected plan and observed iterator-row reduction are the primary evidence. [All timing samples](D6_O01_TIMINGS.tsv)

## Integrity, cleanup and handoff

- All 13 per-table fingerprints matched D4 before and after. Test and development retained 532 core rows and the combined fingerprint `916f9eeb4a406cc36179de1ee3e3c484e848963aa5ce5450f1683baf14ad1e9e`. Ledger totals remained INR 43,319.96 billed, INR 21,387.54 paid and INR 21,932.42 outstanding.
- Test metadata during the indexed phase differed from D2 by exactly the new secondary index row. After cleanup both databases matched D2 metadata, including 21 FK paths, 21 enforced CHECKs, 30 unconditional candidate keys and eight scoped unique indexes. FK checks and strict mode remained active.
- Only the test candidate was removed after recording evidence. The final index decision is experiment-only. Development received no DDL. Original faculty reference fingerprints matched and `git diff --check` passed.
- The four requested O01 names are reserved for genuine Workbench captures in D7. The design, runner and raw outputs document the exact procedure and show actual results for comparison. [Index analysis and viva](../../database/INDEX_OPTIMIZATION_ANALYSIS.md) · [D7 capture manifest](D7_QUERY_CAPTURE_MANIFEST.md)
