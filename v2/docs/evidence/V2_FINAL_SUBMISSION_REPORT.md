# VoltLedger V2 final intermediate submission certification

**11 December 2026, Asia/Kolkata. R9 is technically complete.** The Electricity Bill Management System package for Team T05 passed exact-file MySQL replay, the mandatory faculty artifact audit and independent archive extraction. The local package is ready for the intermediate academic handoff once the revised cutoff and official Google Drive destination are confirmed. Delivery remains pending.

## Release files

| Release item | Verified result |
| --- | --- |
| [T05_Electricity Bill Management System](../../submission-staging/T05_Electricity%20Bill%20Management%20System/) | Exactly **16 files**, **10,794,930 uncompressed bytes** |
| [04_Complete_SQL_Script.sql](../../submission-staging/T05_Electricity%20Bill%20Management%20System/04_Complete_SQL_Script.sql) | **78,229 bytes**, SHA-256 `d430e7c6b97d545303ac26203ebee365dee722d6ebc49556533a0060a5a74376` |
| [T05_Electricity_Bill_Management_System_V2.zip](../../submission-staging/T05_Electricity_Bill_Management_System_V2.zip) | **9,975,151 bytes**, SHA-256 `6e1214ea2c26b83c193a0fe40324dd1dda55ba4d636dcdbe110ae20c8b9051d9` |

## Replay and database verification

The exact staged bytes ran as `voltledger_v2_replay@localhost` against the confirmed empty `voltledger_v2_replay` schema on **MySQL 8.4.13**. The account held nine exact-schema privileges and global USAGE. All five protected schemas rejected access with MySQL 1044. The run began at **00:12:44.451** and ended at **00:12:44.553** Asia/Kolkata, with process exit **0**, final SQL status `PASS`, **zero errors** and **zero warnings**. Two MySQL code 1003 informational notes recorded the EXPLAIN rewrites. [Exact execution and repeat transcript](R9_REPLAY_EXECUTION.txt)

The replay catalog matched all 111 R3 metadata rows, including exact nullability, types, defaults, foreign-key actions, the generated BILL month and hashes of all seven routine bodies. The schema has **7 InnoDB tables, 42 columns, 7 primary keys, 6 alternate keys, 13 candidate keys, 8 foreign keys, 23 enforced CHECKs, 17 indexes and 13 unique indexes**. Full table definitions matched after accounting for populated AUTO_INCREMENT counters. The seven procedures use the local replay identity as definer. [Replayed catalog](R9_REPLAY_METADATA.tsv)

| Canonical relation | Replay rows |
| --- | ---: |
| consumer | 18 |
| meter | 24 |
| meter_reading | 96 |
| tariff | 16 |
| bill | 72 |
| payment | 54 |
| complaint | 20 |
| **Total** | **300** |

All seven fingerprints matched R4. The fresh verification ran **126 assertions with zero violations**. It independently repriced **72 of 72 bills**, matched all **288 slab calculations** and confirmed that the January 2027 schedule left all 72 historical tariff selections in place. The approved audits also confirmed valid complaint ownership, no overpayment or duplicate bills and no demonstration records. [Canonical fingerprints](R9_REPLAY_FINGERPRINTS.tsv) · [Fresh assertions](R9_REPLAY_ASSERTIONS.tsv)

| Financial reconciliation | Actual |
| --- | ---: |
| Consumption | 14,990.128 kWh |
| Total billed | INR 71,812.43 |
| Total paid | INR 44,104.63 |
| Total outstanding | INR 27,707.80 |
| Collection efficiency | 61.4164% |

The ledger reconciled exactly at the end-of-day 9 December 2026 Asia/Kolkata cutoff. Paid-positive, partially paid, unpaid-positive and zero-value bills were **27, 21, 18 and 6**. Of the 39 outstanding bills, 30 were overdue. Receipts were **44 on time and 10 late**. Complaints were **6 OPEN, 6 IN_PROGRESS and 8 RESOLVED**. [Financial and status reconciliation](R9_REPLAY_FINANCIAL_RECONCILIATION.tsv)

## Assessed queries, optimization and repeat safety

| Query | Exact-file replay result |
| --- | --- |
| Q01 INSERT | One eligible consumer inserted with default ACTIVE status |
| Q02 UPDATE | One row updated with the approved contact change |
| Q03 DELETE | One row deleted, zero dependencies and zero demo rows after rollback |
| Q04 INNER JOIN | 72 bill detail rows |
| Q05 LEFT JOIN | 39 outstanding bills |
| Q06 scalar AVG subquery | 11 November bills above the cohort average |
| Q07 correlated EXISTS | Nine distinct consumers with unresolved complaints |
| Q08 GROUP BY and HAVING | Four consumers above the November consumption threshold |

The five analytical grids matched every value and row position from the approved R5 comparison. Both O01 phases returned receipt `VL-R4-R021` and **INR 3,024.83**. The baseline was `ALL` with **54 actual access rows**. The indexed query naturally used `range` on `ix_payment_posted_at` with **one actual access row**, matching the R6 access counts. The script dropped the trial index. The occupied-schema repeat of the exact file exited **1** with expected MySQL error **3141**, before any DDL or DML, and preserved every row, the catalog and sequence counters. [Query comparison](R9_REPLAY_QUERY_COMPARISON.tsv) · [Fresh O01 results](R9_REPLAY_O01.tsv) · [Replay and repeat transcript](R9_REPLAY_EXECUTION.txt)

## Faculty audit and file inventory

The audit covers **A1–A8, B1–B9 and all five upload items**. The seven-entity Chen model, physical schema, normalization document and replay agree on the weak reading and its composite identifier, cardinalities and participation, keys and FKs, 3NF, the generated BILL month, derived tariff selection and complaint XOR. The eight assessed screenshots and four optimization screenshots retain their approved hashes and correspond to the verified SQL outcomes. The optional procedures, COMMIT and ROLLBACK are included. The approved schema has zero triggers. [Faculty audit matrix](R9_FINAL_FACULTY_AUDIT.tsv)

| File | Bytes |
| --- | ---: |
| `01_ER_Diagram.pdf` | 183,115 |
| `02_Relational_Schema_Diagram.pdf` | 130,348 |
| `03_Normalisation_and_Table_Descriptions.pdf` | 849,993 |
| `04_Complete_SQL_Script.sql` | 78,229 |
| `Q01_INSERT.png` | 866,269 |
| `Q02_UPDATE.png` | 710,416 |
| `Q03_DELETE.png` | 1,061,374 |
| `Q04_JOIN_BILLING.png` | 1,092,161 |
| `Q05_JOIN_OUTSTANDING.png` | 1,325,320 |
| `Q06_SUBQUERY_CONSUMPTION.png` | 1,167,270 |
| `Q07_SUBQUERY_COMPLAINTS.png` | 696,442 |
| `Q08_GROUP_BY_HAVING.png` | 823,486 |
| `O01_01_EXPLAIN_BEFORE.png` | 418,140 |
| `O01_02_CREATE_INDEX.png` | 466,938 |
| `O01_03_EXPLAIN_AFTER.png` | 394,522 |
| `O01_04_RESULT_COMPARISON.png` | 530,907 |

The 12 PNGs are inside `05_Query_Output_Screenshots/`. All PNGs decoded successfully. Each PDF opened with searchable text, including every page of the normalization document. The ZIP passed Python CRC checks and a separate `unzip` integrity test. Independent extraction produced one correctly named T05 folder and exactly 16 hash-matching files. The archive contains no duplicate entries, credentials, editable source, logs or macOS metadata. [Full artifact manifest with SHA-256 hashes](R9_FINAL_ARTIFACT_MANIFEST.tsv)

## Preservation and handoff

Fresh read-only before-and-after checks confirmed that all three V1 databases matched D9 and that both persistent V2 databases matched the R3 catalog and R4 canonical fixtures. The restored test-owner CLI authenticated and returned the full R3 catalog. All 16 V1 files, the original V1 ZIP, both R2 PDFs, all 12 R7 screenshots and the approved R8 PDF retained their recorded hashes. The dedicated replay environment remains populated with the verified canonical data. `git diff --check` passed. [Preservation evidence](R9_PRESERVATION.tsv)

The original intermediate notice requires a correctly named team folder and the listed database artifacts. It does not require individual student names, USNs or guide details within this packet. Those details remain unverified and are requested by the separate full-report template. Team T05 and institutional details are verified. The earlier notice gives 7 December 2026. The revised cutoff and official Drive link are unconfirmed. The later application and full course report remain separate work. [Intermediate faculty notice](../../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [Departmental template](../../../docs/references/dbms-report-format.pdf)
