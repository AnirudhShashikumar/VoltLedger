# R6 observed index optimization and verification

**10 December 2026, Asia/Kolkata. R6 complete.** MySQL 8.4.13 selected the temporary `ix_payment_posted_at` B-tree on the 54-payment canonical V2 test fixture. The access iterator dropped from **54 rows to 1**, a **98.15% reduction**. The before and after runs returned **one payment for INR 3,024.83**, receipt `VL-R4-R021`. The index was removed and the test schema was restored. [Academic analysis](../database/INDEX_OPTIMIZATION.md) · [Execution metrics](R6_O01_METRICS.tsv)

## Query and plan evidence

The exact O01 statement uses `COUNT(*)` and `SUM(amount_inr)` over `payment.posted_at` in the UTC interval **[2026-11-18 18:30:00, 2026-11-19 18:30:00)** for 19 November in Asia/Kolkata. Both phases used the same bytes, date bounds, MySQL session and optimizer settings. Each phase refreshed payment statistics successfully. The statement file SHA-256 is `a2bb3043d72e441ea54f50989f71289698a1e4bc63e9040accfbe512f26ed6d9`. [Portable O01 statement](../../database/optimization/O01_payment_date_range.sql)

| Evidence | Baseline | With the trial index |
| --- | --- | --- |
| Traditional `EXPLAIN` access | `ALL`, `Using where` | `range`, `Using index condition` |
| Possible key, selected key | `NULL`, `NULL` | `ix_payment_posted_at`, `ix_payment_posted_at` |
| Selected key length | `NULL` | 8 bytes |
| Estimated access rows, estimated filtered percentage | 54, 11.11% | 1, 100.00% |
| `EXPLAIN ANALYZE` access | Table scan, 54 rows × 1 loop | Index range scan, 1 row × 1 loop |
| Rows after the date predicate | 1, from the Filter iterator | 1, from the range iterator |
| Aggregate output | 1 row, 1 payment, INR 3,024.83 | 1 row, 1 payment, INR 3,024.83 |
| Aggregate time in the saved `EXPLAIN ANALYZE` | 0.0288 ms to emit the row | 0.00950 ms to emit the row |

The JSON plan and `SHOW INDEX` entries confirm the access path and index shape. The indexed catalog differed by one visible, non-unique B-tree key on `posted_at` only. The optimizer selected it without hints or settings changes. The independently filtered R4 snapshot, matching receipt grid and aggregate all agreed exactly. A larger benchmark was unnecessary to demonstrate index use on the canonical fixture. [Raw baseline evidence](R6_O01_BEFORE.txt) · [Raw indexed evidence](R6_O01_AFTER.txt)

## Timing measurement

After the plan capture, each phase ran three warm-ups and nine measured `EXPLAIN ANALYZE` executions in the same connection. The metric is the aggregate iterator’s server-reported time to emit its row. The median moved from **0.0164 ms** to **0.00392 ms**, **76.10% lower** and **4.18×** as a before-to-after ratio for this run. All 24 samples showed the same respective access rows and loops. Timing ranges were 0.0132–0.0203 ms before and 0.00371–0.0118 ms after. These instrumented timings represent a small warm-session experiment. Client time, end-to-end latency and large-volume performance remain outside its scope. [Warm-ups and measured samples](R6_O01_TIMINGS.tsv)

## Privileges and preservation

- The exact test owner grant added only `INDEX` after the provisioning checkpoint. The test owner could create and drop the secondary index and remained isolated from development and all three V1 schemas. The two runtime accounts retained `SELECT` and `EXECUTE`. The owner’s `INDEX` grant remains available for the R7 Workbench reproduction once R7 is approved. [Provisioning checkpoint](R6_PROVISIONING_CHECKPOINT.md) · [Effective grant and denial evidence](R6_O01_EXECUTION.tsv)
- The explicit `DROP INDEX` restored all 17 baseline indexes, including 13 unique indexes. A separate catalog query returned zero trial entries and zero rows for the reserved R5 consumer. Test and development matched the R3 metadata checksum `00487ff4c5c6f73579c697269077c9daf48e660833e24e9f731a3cc3191adf22`, including seven InnoDB tables, 42 columns, eight foreign keys and 23 enforced CHECKs. Sequence values were also unchanged. Development was checked through read-only commands. [Cleanup transcript](R6_O01_CLEANUP.txt) · [Metadata and sequence checks](R6_O01_EXECUTION.tsv)
- Each schema kept all 300 records, including 54 payments. Every pre- and post-run relation fingerprint matched R4, and the combined SHA-256 stayed `449c1384bc8c29ec85a57a6114e5d190e82cd0881f0075fbeea77ba86f744114`. The ledger remained INR 71,812.43 billed, INR 44,104.63 paid and INR 27,707.80 outstanding. The assessed R5 SQL files and bundle also matched their audited contents. [Fixture and ledger preservation](R6_FIXTURE_PRESERVATION.tsv) · [Execution checks](R6_O01_EXECUTION.tsv)
- The three original databases each matched their 13-table, 532-row V1 baseline. All 16 original files matched the Git objects, D9 hashes and ZIP entries. The archive itself matched its R0 SHA-256. The two V1 verification transcripts matched byte for byte. [V1 before](R6_V1_BEFORE.tsv) · [V1 after](R6_V1_AFTER.tsv)

## Reproduction and R7 handoff

The first runner invocation stopped before DDL because the fixture decoder returned a `Decimal` amount and the precheck compared it to a string. The check now compares exact decimals. The V1 verifier also recognizes the confirmed T05 path in the current Git checkpoint and independently checks the whole original archive hash. R4 verify-only mode and R5 preflight accept the exact test-owner profile while R3's standard preflight remains strict.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 v2/database/optimization/run_o01.py /tmp/voltledger-r6
```

| Area | Deliverables |
| --- | --- |
| Portable SQL and execution | [Query](../../database/optimization/O01_payment_date_range.sql), [CREATE](../../database/optimization/O01_create_test_index.sql), [DROP](../../database/optimization/O01_drop_test_index.sql) and [runner](../../database/optimization/run_o01.py) |
| Academic material | [Optimization analysis and viva explanation](../database/INDEX_OPTIMIZATION.md) and [12-image capture manifest](R7_QUERY_CAPTURE_MANIFEST.md) |
| Verification | The raw plans, timing samples, metrics, cleanup, fixture snapshots and V1 transcripts linked above |
| Tracking | [V2 README](../../README.md), [master plan](../MASTER_PLAN.md), [faculty traceability](../REQUIREMENTS_TRACEABILITY.md), [project status](../../../docs/planning/PROJECT_STATUS.md) and [decision log](../../../docs/planning/DECISION_LOG.md) |

R7 is ready for explicit approval. Authentic Workbench capture remains at R7, and clean replay of the consolidated submission remains at R9.

The 12 manifest filenames, local links and syntax checks passed. The manifest's comparison SQL returned `exact_match = 1` in a read-only syntax check. `git diff --check` passed.
