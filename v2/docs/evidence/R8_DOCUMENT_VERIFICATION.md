# R8 academic document verification

**10 December 2026, Asia/Kolkata. R8 complete.** The intermediate submission document is **ELECTRICITY BILL MANAGEMENT SYSTEM — Normalization and Table Descriptions**, VoltLedger V2, Team T05. The cover uses the verified institution, department, programme, course, academic year and team identifier. The available authoritative records did not verify a student roster, USNs or a guide name. The cover omits those fields and any signatures or approval statement.

## Deliverables

| Artifact | Release details |
| --- | --- |
| [Submission PDF](../../submission-staging/T05_Electricity%20Bill%20Management%20System/03_Normalisation_and_Table_Descriptions.pdf) | 24 A4 pages, **849,993 bytes**, SHA-256 `e973f80ea811bdb5623d31f833846d57d22166df3ed78b2f4d0381180098d882` |
| [Editable DOCX](../academic/VoltLedger_V2_Normalization_and_Table_Descriptions.docx) | **64,030 bytes**, SHA-256 `282139f04dace692f78bcf3c896112837ab8e74c466e35a54c54a53f2b444492` |

The editable document uses native Word text, heading styles and tables. The A3 diagrams remain companion files at full resolution. The document includes the entity and relationship summaries and the complete relational notation on A4. [Approved Chen PDF](../../submission-staging/T05_Electricity%20Bill%20Management%20System/01_ER_Diagram.pdf) · [Approved schema PDF](../../submission-staging/T05_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf)

## Section outline

| Section | Printed page |
| --- | ---: |
| Cover | Unnumbered |
| Contents | i |
| 1. Project introduction | 1 |
| 2. Conceptual design | 2–3 |
| 3. Relational schema and keys | 4 |
| 4. Functional dependencies | 5 |
| 5. Worked normalization example | 6–8 |
| 6. Relation-by-relation normalization | 9–11 |
| 7. Complete table descriptions | 12–15 |
| 8. Referential integrity | 16 |
| 9. Declarative constraints | 17–18 |
| 10. Guarded operations and tariff calculation | 19 |
| 11. Implementation verification | 20 |
| 12. Faculty requirement mapping | 21 |
| 13. Conclusion and references | 22 |

## Keys, dependencies and normalization

The audit enumerated candidate-key closures against the approved FD basis, checked all proper key subsets for partial non-prime dependencies, and tested the formal 3NF condition for nontrivial singleton dependencies. The fixture was used to verify implementation figures. The business model and enforced uniqueness establish the dependencies. [R1 FD basis](../R1_SEVEN_ENTITY_ARCHITECTURE.md) · [R1.1 compatibility verification](R1_1_TECHNICAL_VERIFICATION.md) · [Executed MySQL test catalog](R3_METADATA_TEST.tsv)

| Physical relation | Columns | Candidate keys, with the primary key first | Verified conclusion |
| --- | ---: | --- | --- |
| `consumer` | 7 | `consumer_id`, `consumer_ref` | 3NF |
| `meter` | 5 | `meter_id`, `meter_number` | 3NF |
| `meter_reading` | 4 | `(meter_id, reading_month)` | 3NF |
| `tariff` | 4 | `tariff_id`, `(effective_month, lower_kwh)` | 3NF |
| `bill` | 7 | `bill_id`, `(meter_id, opening_month)`, `(meter_id, closing_month)` | 3NF. The two month FDs violate BCNF. |
| `payment` | 6 | `payment_id`, `receipt_ref` | 3NF |
| `complaint` | 9 | `complaint_id` | 3NF |
| Total | **42** | **13 candidate keys, 7 primary and 6 alternate** | **7 of 7 satisfy 3NF** |

The full reading key identifies one cumulative observation and supports both BILL reading roles. The BILL month columns determine one another on the enforced first-of-month domain. Each belongs to a different alternate key, so both are prime and the month FDs satisfy 3NF. Two composite FKs pin the readings to the same meter. Tariff applicability is resolved by the latest effective schedule for the opening month. Its upper breakpoint comes from the next band, with an open-ended final band. Each complaint carries exactly one context reference. For bill-linked cases, the owner is resolved through BILL and METER. [Technical audit](R8_DOCUMENT_AUDIT.tsv)

### Worked example

The illustrative October statement has opening and closing readings of 1,250.000 and 1,600.000 kWh, four tariff bands, two receipts and two complaint contexts. The 350 kWh bill totals INR 1,725.00 by rounding exact DECIMAL charges per slab before summing. The normalization example makes the receipt rows atomic and uses their actual illustrative grain to identify the composite keys and partial dependencies. It separates receipt from bill facts and then removes duplicated meter and consumer descriptors. The shared determinants `bill_id`, `meter_number` and `consumer_id` witness the lossless FD-based splits. The final bill reconstructs its readings through two joins on complete reading keys. Independent tariff, receipt and complaint groups retain their own grains. The report specifies which dependencies are locally enforceable and which cross-row rules depend on guarded transactions or query logic.

## Physical and execution audit

- The dictionary matches all **42** physical columns to R3, including MySQL type and precision, nullability, defaults, generated expressions, AUTO_INCREMENT, key membership and applicable CHECKs. It verifies seven InnoDB tables, **17 original indexes** and **13 unique indexes**. [R3 dictionary](../database/DATA_DICTIONARY.md) · [R3 catalog](R3_METADATA_TEST.tsv)
- All **eight foreign keys** have ordered source and target columns, both referential actions and a business purpose. All eight use `NO ACTION` for updates and deletes. The opening and closing reading references each count as one composite FK. [Physical schema verification](../database/PHYSICAL_SCHEMA_VERIFICATION.md)
- All **23 enforced CHECKs** are listed with their predicates, purposes and rejected examples. The report distinguishes row-local declarations from read and write routines, transaction rules, derived queries and application responsibilities. [Constraint enforcement matrix](../database/CONSTRAINT_ENFORCEMENT_MATRIX.md) · [R3 execution results](R3_CONSTRAINT_TEST_RESULTS.tsv)
- R3 recorded **138 passing results** in the persistent test run. R4 independently checked **72 bills and 288 slab calculations per snapshot** and ran 126 assertions on three snapshots, for **378 executions with zero violations**. Each canonical schema has **300 rows**, comprising 18 consumers, 24 meters, 96 readings, 16 tariff rows, 72 bills, 54 payments and 20 complaints. [R3 verification](R3_IMPLEMENTATION_VERIFICATION.md) · [R4 verification](R4_SEED_VERIFICATION.md)
- At the academic cutoff of 9 December 2026 end of day in Asia/Kolkata, the fixture totals **14,990.128 kWh**, **INR 71,812.43 billed**, **INR 44,104.63 paid** and **INR 27,707.80 outstanding**, with **61.4164%** collection efficiency. The report gives execution dates separately. [Financial reconciliation](R4_FINANCIAL_RECONCILIATION.tsv)
- R5 completed **32 assessed executions** with zero independent result-grid differences. R6 verified **54 to 1 actual access rows**, a **98.15% reduction**, with the same **INR 3,024.83** result and verified removal of the trial index. R7 verified **12 genuine Workbench captures**. [R5 query verification](R5_QUERY_EXECUTION_RESULTS.md) · [R6 optimization verification](R6_OPTIMIZATION_RESULTS.md) · [R7 capture verification](R7_SCREENSHOT_VERIFICATION.md)

## Page inspection and faculty coverage

The final 24-page export passed the individual visual review. The inspection checked A4 sizing, font and heading consistency, section numbering, legibility, page breaks, table bounds, mathematical characters and cover details. Identifier wraps and table spacing found in the first review were corrected and the seven affected pages re-inspected. The remaining 17 final page rasters matched the individually reviewed pages pixel for pixel. The PDF has selectable text on every page and embedded Times New Roman. All 13 contents entries point to the correct numbered page from both title and page-number links. The audit recorded **93 successful technical controls**. [Page review](R8_PAGE_REVIEW.tsv) · [Technical audit](R8_DOCUMENT_AUDIT.tsv)

Section 12 maps **FD-A01 through FD-A08** to the report and the two diagrams, including entities, attributes and keys, cardinalities and participation, professional diagram exports, relational mapping, 3NF, the worked example, FDs, referential and other integrity constraints, and the complete dictionary. The intermediate document supports CO1–CO4 with the existing SQL evidence. CO5 and the full course report remain separate. FD-U03 is staged and verified. [Faculty requirements crosswalk](../REQUIREMENTS_TRACEABILITY.md)

## Preservation and staging

The protected catalog and canonical data checks used read-only queries against MySQL 8.4.13. Both V2 runtimes returned all 111 expected catalog rows with routine identity and access fields. Their visible catalog matched the R3 baseline. The live test routine bodies and creation SQL mode were outside runtime visibility. The retained R7 Workbench owner digest supplies that full test comparison. A supplemental read-only check with the existing development owner matched the full R3 development catalog, including procedures. Both runtime before-and-after data snapshots matched R4 on every relation fingerprint, ledger figure and the date-range result. Each schema retained 300 rows and the combined data SHA-256 `449c1384bc8c29ec85a57a6114e5d190e82cd0881f0075fbeea77ba86f744114`. The reported V2 test-owner CLI authentication failure remains open and was not retested in R8.

The read-only V1 verifier checked all three original schemas against D9. Each retained 13 tables and 532 rows with matching fingerprints. All **16 original V1 files** matched Git, the T05 folder, the original ZIP members and the recorded D9 hashes. The original V1 ZIP also matched its R0 SHA-256 and passed its CRC checks. Both R2 PDFs and all 12 R7 PNGs retained their approved hashes. The V2 T05 directory has exactly **15 artifacts**, comprising three PDFs and 12 PNGs. [Preservation results](R8_PRESERVATION.tsv)

## R9 readiness

The document package is ready for R9 review. R9 awaits approval to build and replay the consolidated SQL in the isolated V2 replay schema, verify the final 16-file package, and check its handoff prerequisites.
