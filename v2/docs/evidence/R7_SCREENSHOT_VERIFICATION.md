# R7 Workbench screenshot verification

**10 December 2026, Asia/Kolkata. R7 complete.** Twelve newly captured MySQL Workbench 26.10.0 screenshots passed individual review and were staged with the two approved R2 diagrams. Workbench executed all screenshot SQL using `voltledger_v2_test@localhost` on MySQL 8.4.13. The project owner authenticated locally. The desktop bridge operated the editor and captured the full Workbench window. The final PNGs retain every pixel of the decoded native capture. [Capture transcript](R7_CAPTURE_TRANSCRIPT.md) · [Image inventory and SHA-256 hashes](R7_SCREENSHOT_MANIFEST.tsv)

## Staged captures and visual review

All images are **2940 × 1846 pixels**. Each review checked the intended SQL, active test connection, relevant result columns, execution output, readability and credential hygiene. Longer result grids show representative rows with the Workbench total. The two EXPLAIN grids expose the full selected key and estimated-row columns.

| Staged PNG | Bytes | Verified evidence |
| --- | ---: | --- |
| `Q01_INSERT.png` | 866269 | One inserted consumer, `VL-R5-CRUD-001`, with the `ACTIVE` default. |
| `Q02_UPDATE.png` | 710416 | One affected row for the unique reference, with new phone `DEMO-R5-0101`. The original-value tab showed `DEMO-R5-0100`. |
| `Q03_DELETE.png` | 1061374 | Guarded DELETE, one affected row, zero remaining rows and the visible `ROLLBACK`. Zero dependencies and zero after rollback were separately checked in the result tabs. |
| `Q04_JOIN_BILLING.png` | 1092161 | 72 rows, both composite meter-reading joins, derived usage, billing and representative results. |
| `Q05_JOIN_OUTSTANDING.png` | 1325320 | 39 rows, preaggregated receipts, unpaid and partially paid balances and overdue status. |
| `Q06_SUBQUERY_CONSUMPTION.png` | 1167270 | 11 rows above the November mean of `223.2504167` kWh, with the scalar AVG and strict comparison visible. |
| `Q07_SUBQUERY_COMPLAINTS.png` | 696442 | Nine distinct qualifying consumers, both ownership paths and unresolved status filtering. |
| `Q08_GROUP_BY_HAVING.png` | 823486 | Four consumers above 500 kWh, including C001 at 535.375 kWh and C004 at 554.500 kWh across two meters each. |
| `O01_01_EXPLAIN_BEFORE.png` | 418140 | Identical payment-date predicate, `ALL`, `NULL` key and 54 estimated rows. |
| `O01_02_CREATE_INDEX.png` | 466938 | Trial CREATE and live metadata showing `ix_payment_posted_at`, `posted_at`, column order 1, `BTREE` and visible. Workbench recorded the successful CREATE in its Output tab. |
| `O01_03_EXPLAIN_AFTER.png` | 394522 | Natural `range` access, key `ix_payment_posted_at`, 8-byte key length and one estimated row. |
| `O01_04_RESULT_COMPARISON.png` | 530907 | One payment and INR 3,024.83 in each phase, matching receipt `VL-R4-R021` and `exact_match = true`. |

## Query verification

- Workbench digests for all five complete analytical grids matched the independent R5 results, covering **135 rows** in canonical order. Q04 reconciled 14,990.128 kWh and INR 71,812.43 billed. Q05 reconciled INR 37,405.27 billed, INR 9,697.47 paid, and INR 27,707.80 outstanding. Its 39 results include 18 unpaid, 21 partially paid and 30 overdue bills. [Full-grid comparison](R7_ANALYTICAL_GRID_COMPARISON.tsv) · [Observed Workbench controls](R7_WORKBENCH_CHECKS.tsv)
- The R6 optimization reproduced on the canonical 54-payment fixture in Workbench. Both plans used the UTC interval `[2026-11-18 18:30:00, 2026-11-19 18:30:00)` for 19 November in Asia/Kolkata. The results compared values captured from the actual queries and receipt in the two phases. [R6 measured plans](R6_OPTIMIZATION_RESULTS.md) · [R7 execution sequence](R7_CAPTURE_TRANSCRIPT.md)

## Cleanup and preservation

| Check | Actual result |
| --- | --- |
| CRUD cleanup | Each mutation affected one row. The reserved consumer was absent after DELETE, after ROLLBACK and at final verification. Workbench returned to `AUTO-COMMIT ON`. The next test consumer ID advanced to `910007`. |
| Trial index cleanup | Zero candidate entries after `DROP INDEX`. All 17 original indexes, including 13 unique indexes, were restored. The exact test-owner `INDEX` grant remains scoped to test. |
| Physical metadata | Both V2 schemas matched the R3 catalog SHA-256 `00487ff4c5c6f73579c697269077c9daf48e660833e24e9f731a3cc3191adf22`. Each still has seven InnoDB tables, 42 columns, eight FKs and 23 enforced CHECKs. |
| Canonical data and development | Each schema retained 300 records and all seven R4 fingerprints. The ledger remained INR 71,812.43 billed, INR 44,104.63 paid and INR 27,707.80 outstanding. Development was verified read-only. |
| Original V1 databases and artifacts | All three original databases matched D2/D9. All 16 original submission files and the original ZIP passed before and after verification. The two V1 outputs match byte for byte. |
| R2 and V2 staging | Both approved R2 PDFs matched their original SHA-256 hashes. V2 staging contains exactly **14 artifacts** and totals 9,553,245 PNG bytes plus the two PDFs. |

The test-owner CLI login returned MySQL 1045 during the final audit. The authenticated Workbench owner returned the complete R3 catalog digest and the separate test runtime login verified the fixture. These checks covered post-capture preservation. The CLI login path remains unavailable for future owner commands until its local authentication is restored. [Metadata SQL](../../database/verification/R7_WORKBENCH_METADATA_CHECK.sql) · [V2 fingerprints before and after](R7_FIXTURE_PRESERVATION.tsv) · [V1 preservation](R7_V1_AFTER.tsv)

The staged files, image hashes, links and `git diff --check` passed. The project status, V2 master plan and faculty traceability record completion. The R8 academic document awaits approval. [V2 staging](../../submission-staging/T05_Electricity%20Bill%20Management%20System/) · [V2 master plan](../MASTER_PLAN.md) · [Faculty traceability](../REQUIREMENTS_TRACEABILITY.md)
