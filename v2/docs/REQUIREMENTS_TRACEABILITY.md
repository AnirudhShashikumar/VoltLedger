# V2 requirements traceability

**11 December 2026.** R0–R9 are complete. The intermediate packet passed the exact SQL replay and release audit. Application evidence and the full course report remain separate gates. [Final faculty audit](evidence/R9_FINAL_FACULTY_AUDIT.tsv) · [Final certification](evidence/V2_FINAL_SUBMISSION_REPORT.md)

## Faculty intermediate requirements

Legacy IDs identify the same entries in the [faculty notice](../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) and the [V1 notice crosswalk](../../docs/planning/DEADLINE_REQUIREMENTS_TRACEABILITY.md). The updated exact count comes from the explicit V2 brief and faculty maximum in the [decision log](../../docs/planning/DECISION_LOG.md#seven-entity-faculty-revision).

| Faculty or V2 requirement | V2 coverage | Planned acceptance evidence | Status |
| --- | --- | --- | --- |
| V2 cap and FD-A01, A04. Entity attributes, keys and relational mapping | Seven named entities, seven tables and a genuine weak reading | R2 unified Chen/schema diagrams, R3 base-table inventory and R8 sections 2 and 3. | Verified |
| FD-A02. Relationships, cardinality and participation | Nine named conceptual relationships, two reading roles, one identifying relationship and complaint XOR | R2 verified all 18 endpoints and Chen symbols. R8 section 2 documents both endpoints of every relationship. | Verified |
| FD-A03. Approved ER editor | draw.io Desktop native source and one landscape vector PDF | R2 editor round-trip, searchable export and visual review. R8 section 2 points to the A3 PDF. | Verified |
| FD-A05. All relations in 3NF with a worked example | Candidate keys, FDs including generated prime month FDs, individual proofs and UNF-to-3NF example | R8 sections 4–6 verify every candidate key and FD basis, with lossless worked splits and a formal 3NF analysis per relation. [Technical audit](evidence/R8_DOCUMENT_AUDIT.tsv) | R8 verified |
| FD-A06. Relational schema arrows | All 42 columns and eight FK-to-PK arrows. Conceptual tariff selection documented. | R2 PDF matched R3 metadata. R8 sections 3 and 8 identify all eight ordered FK paths. | Verified |
| FD-A07–A08. Constraints, types and descriptions | Dictionary shows executed nullability, defaults, domains, keys and restrictive FK rules. Guarded operations cover nonlocal invariants. | R8 sections 7–10 document 42 columns, seven PKs, six AKs, eight FKs and 23 CHECKs against executed R3 evidence. | R8 verified |
| FD-B01. Actual MySQL implementation | Seven InnoDB tables on dedicated V2 MySQL 8.4.13 schemas | Exact staged R9 file exited 0 and matched the full R3 catalog. | R9 verified |
| FD-B02 and T03. At least 10–15 meaningful sample rows in main relations | 300 deterministic synthetic records. Every table has at least 16, with 16 tariff rows in four schedules. | R9 matched all seven fingerprints and independently repriced 72 bills and 288 slabs. | R9 verified |
| FD-B03–B04. Eight queries with outputs and INSERT, UPDATE, DELETE | Q01–Q03 transaction with eligible consumer, immediate affected counts and rollback | R9 confirmed one affected row per mutation and the reserved row absent after rollback. All eight screenshots matched R7. | R9 verified |
| FD-B05. At least two JOIN queries | Q04 detailed bill report, Q05 preaggregated payment left join for balances | Replay matched all 72 billing rows and 39 outstanding bills against the independent results. | R9 verified |
| FD-B06. At least two subqueries | Q06 monthly usage average, Q07 correlated EXISTS for unresolved ownership | Replay matched all 11 above-average bills and nine distinct consumers through both complaint ownership paths. | R9 verified |
| FD-B07. Aggregate, GROUP BY and HAVING | Q08 per-consumer usage | Replay matched four November consumers. Two qualified by combining meters. | R9 verified |
| FD-B08. Experiment and index in use | O01 payment-date access | R9 matched R6 natural range selection, the 54-to-one actual access counts, result parity and trial-index removal. All four R7 images retained their hashes. [R9 optimization evidence](evidence/R9_REPLAY_O01.tsv) | R9 verified |
| FD-B09. Optional procedures, trigger and COMMIT/ROLLBACK | Six guarded write routines and one read-only tariff helper. | R3 verified guarded commits, rollback and concurrency. R9 replay included seven procedures, seed COMMIT and CRUD ROLLBACK. The approved schema uses zero triggers. | Optional coverage verified |
| FD-U01–U02. Required diagrams | `01_ER_Diagram.pdf` and `02_Relational_Schema_Diagram.pdf` | Both staged A3 PDFs retained the R2 hashes and opened with searchable text. | R9 verified |
| FD-U03. Normalisation and table descriptions | `03_Normalisation_and_Table_Descriptions.pdf` and internal editable DOCX | The 24-page searchable PDF matched R8. The DOCX remains outside the submission archive. | R9 verified |
| FD-U04. Complete SQL | `04_Complete_SQL_Script.sql` | Exact file replayed successfully, matched the canonical baselines and rejected an occupied-schema repeat before writes. | R9 verified |
| FD-U05 and V2 brief. Screenshots | Eight query and four optimization captures inside `05_Query_Output_Screenshots/` | All 12 genuine Workbench PNGs passed decoding and retained their R7 hashes. | R9 verified |
| FD-T01–T02. Understand the design and complete ER before physical work | Review weak keys, tariff selection and ownership. Completed ER design precedes the R3 full migration. | R1.1 technical record and R2 diagram review. Team walkthrough remains. | Diagram order met |
| FD-00–FD-01, FD-U00. Deadline, destination and team naming | Prior date preserved. V2 uses confirmed T05. | The final ZIP contains one correctly named T05 folder and 16 verified files. Revised cutoff, official destination and delivery remain administrative. | Local package verified |

## Course requirements and assessment

| Criterion | Faculty source and V2 outcome | Proof and status |
| --- | --- | --- |
| CO1 Requirements and documentation | The problem is incorrect reading-driven bills and poor tracking of payment and complaints. Functional delivery includes the registration-to-reading-to-bill path, payments and cases. Quality requirements cover exact paise, stable history, safe errors, repeatable setup and data integrity. | R8 sections 1 and 11 cover objectives and observed database behaviour. The prescribed full course report remains pending. |
| CO2 ER and conceptual design | Six strong entities plus METER_READING with a total identifying dependency on METER. | R1.1 finalized model and R2 inspected one-page export and native source. |
| CO3 SQL and optimization | DML, two joins, two subqueries, aggregation and actual EXPLAIN with sensible edge tests. | R9 replay verified all assessed queries and matched R6 optimization against the canonical fixture and R7 outputs. |
| CO4 Normalization and schema | Document exactly seven relations with a full data dictionary and a formal 3NF proof for each. | R8 sections 3–9 cover FDs, decomposition, proofs, dictionary and integrity. R9 matched the executed catalog and approved diagrams. |
| CO5 DB–UI connectivity, CRUD, usability and error handling | Original requirement stands. The intermediate R0–R9 packet covers SQL-level CRUD. A later authorized implementation must demonstrate real database-backed Create, Read, Update, Delete and useful validation/constraint errors without additional tables. | Full CO5 remains pending beyond R9. Workbench screenshots demonstrate SQL and support CO3. |
| Overall course report conventions | Retain the full report's analysis, applicable SDG 9, database, application integration, testing, evidence, references and approved front matter. Apply the template's relevant presentation rules to the shorter intermediate PDF. | R8 document complete with verified T05 cover details. Full report and faculty-use CCA forms pending at the separate final-report gate. |

[Topic 21](../../docs/references/problem-statement.png) · [Project requirements](../../docs/references/project-requirements.png) · [CCA rubric](../../docs/references/assessment-rubric.png) · [Faculty report template](../../docs/references/dbms-report-format.pdf)

## Domain and quality checks

| ID | Requirement | R1 coverage and future verification |
| --- | --- | --- |
| VR-01 | Manage consumers and meters, including safe deletion | CONSUMER/METER ownership and status, R1-T08. R3 verified dependency protection and R5 verified disposable consumer CRUD. |
| VR-02 | Register monthly cumulative observations, enforce chronology and pin adjacent bill endpoints | R3 verified weak PK, two exact same-meter FKs, neighbor-aware write guard and immutable used readings. |
| VR-03 | Calculate exact progressive charges, preserve past applicability and prevent duplicates | R9 independently verified all 72 posted amounts and unchanged historical tariff assignments after appending the fourth schedule. |
| VR-04 | Track full, partial, no payment and overdue, and prevent overpayment | R4 reconciled all payment amounts and derived statuses at the fixed reference date. R5 verified the assessed as-of rollup. |
| VR-05 | Register and resolve complaints with consistent ownership | R4 verified all 20 complaint records. R5 verified both ownership paths in the unresolved-consumer report. |
| VR-06 | Safe and repeatable MySQL operations | R9 verified the exact scoped grants and protected-schema denials. The exact file ran successfully on a fresh target and rejected a populated replay before writes. |
| VR-07 | Preserve implementation history and publish only authentic synthetic evidence | R9 verified the protected V1 and V2 catalogs, fixtures and approved artifacts. The 16-file ZIP passed CRC, extraction and hash parity. [R9 preservation](evidence/R9_PRESERVATION.tsv) |

[R1 architecture and test design](R1_SEVEN_ENTITY_ARCHITECTURE.md) · [R0 preservation](R0_REQUIREMENTS_AND_PRESERVATION.md) · [V2 milestones, time and risks](MASTER_PLAN.md) · [R5 expectations and R6 candidate](evidence/R4_EXPECTED_QUERY_RESULTS.md)
