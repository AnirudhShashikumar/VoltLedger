# V2 requirements traceability

**10 December 2026.** R0–R5 are complete. Optimization, Workbench capture, exact replay and application evidence remain at their respective gates. [R2 diagrams](evidence/R2_DIAGRAM_VERIFICATION.md) · [R3 implementation](evidence/R3_IMPLEMENTATION_VERIFICATION.md) · [R4 dataset](evidence/R4_SEED_VERIFICATION.md) · [R5 assessed execution](evidence/R5_QUERY_EXECUTION_RESULTS.md)

## Faculty intermediate requirements

Legacy IDs identify the same entries in the [faculty notice](../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) and the [V1 notice crosswalk](../../docs/planning/DEADLINE_REQUIREMENTS_TRACEABILITY.md). The updated exact count comes from the explicit V2 brief and faculty maximum in the [decision log](../../docs/planning/DECISION_LOG.md#seven-entity-faculty-revision).

| Faculty or V2 requirement | V2 coverage | Planned acceptance evidence | Status |
| --- | --- | --- | --- |
| V2 cap and FD-A01, A04. Entity attributes, keys and relational mapping | Seven named entities, seven tables and a genuine weak reading | R2 unified Chen/schema counts and R3 verified persistent base-table count. | R3 verified |
| FD-A02. Relationships, cardinality and participation | Nine named conceptual relationships, two reading roles, one identifying relationship and complaint XOR | All 18 endpoints and Chen symbols checked in the release page | R2 verified |
| FD-A03. Approved ER editor | draw.io Desktop native source and one landscape vector PDF | Editor round-trip, one-page searchable export and visual review | R2 verified |
| FD-A05. All relations in 3NF with a worked example | Candidate keys, FDs including generated prime month FDs, individual proofs and UNF-to-3NF example | R1.1 dependency review complete. R8 report export remains. | Design confirmed |
| FD-A06. Relational schema arrows | All 42 columns and eight FK-to-PK arrows. Conceptual tariff selection documented. | R2 diagram and staged asset checked against actual R3 metadata and key paths. | R3 verified |
| FD-A07–A08. Constraints, types and descriptions | Dictionary shows executed nullability, defaults, domains, key/alternate key and restrictive FK rules. Guarded operations cover nonlocal invariants. | R3 full metadata, 23 CHECKs and positive/negative tests. R8 reproduces the dictionary in the academic report. | R3 verified |
| FD-B01. Actual MySQL implementation | Seven InnoDB tables on dedicated V2 MySQL 8.4.13 schemas | R3 test and development migration and empty-schema parity. R9 fresh replay remains. | R3 verified |
| FD-B02 and T03. At least 10–15 meaningful sample rows in main relations | 300 deterministic synthetic records. Every table has at least 16, with 16 tariff rows in four schedules. | R4 verified table counts, matching fingerprints and independent pricing for all 72 bills. | R4 verified |
| FD-B03–B04. Eight queries with outputs and INSERT, UPDATE, DELETE | Q01–Q03 transaction with eligible consumer, immediate affected counts and rollback | Four runs confirmed one affected row per mutation and the reserved row absent after rollback. R7 files and R9 replay remain. | R5 verified |
| FD-B05. At least two JOIN queries | Q04 detailed bill report, Q05 preaggregated payment left join for balances | Verified 72 billing rows and 39 outstanding bills. Both full grids and financial totals matched independently. | R5 verified |
| FD-B06. At least two subqueries | Q06 monthly usage average, Q07 correlated EXISTS for unresolved ownership | Verified 11 November bills above the mean and nine distinct consumers through both complaint ownership paths. | R5 verified |
| FD-B07. Aggregate, GROUP BY and HAVING | Q08 per-consumer usage | Verified four qualifying November consumers. Two qualified by combining meters. | R5 verified |
| FD-B08. Experiment and index in use | O01 payment-date access | R6 verified the read-only baseline, including one of 54 receipts and all original index definitions. The test owner needs `INDEX` before plan comparison. R7 capture and R9 parity remain. [Provisioning checkpoint](evidence/R6_PROVISIONING_CHECKPOINT.md) | Provisioning pending |
| FD-B09. Optional procedures, trigger and COMMIT/ROLLBACK | Six guarded write routines and one read-only tariff helper. | R3 verified commits, failures, rollback and concurrent writes. R5 verified assessed demonstration rollback. R9 cleanup remains. | R3 and R5 verified |
| FD-U01–U02. Required diagrams | `01_ER_Diagram.pdf` and `02_Relational_Schema_Diagram.pdf` | R2 staged single-page, searchable A3 PDFs. R9 package audit remains. | R2 staged and verified |
| FD-U03. Normalisation and table descriptions | `03_Normalisation_and_Table_Descriptions.pdf` and internal editable DOCX | R8 visual and technical review, R9 audit | Pending |
| FD-U04. Complete SQL | `04_VoltLedger_Complete_SQL.sql` | R9 exact script hash, clean replay, expected results and cleanup | Pending |
| FD-U05 and V2 brief. Screenshots | Eight query and four optimization captures inside `05_Query_Output_Screenshots/` | The [assessed query manifest](evidence/R7_QUERY_CAPTURE_MANIFEST.md) is ready. R7 captures 12 authentic Workbench images and R9 audits membership. | Capture pending |
| FD-T01–T02. Understand the design and complete ER before physical work | Review weak keys, tariff selection and ownership. Completed ER design precedes the R3 full migration. | R1.1 technical record and R2 diagram review. Team walkthrough remains. | Diagram order met |
| FD-00–FD-01, FD-U00. Deadline, destination and team naming | Prior date preserved. V2 uses confirmed T05. | R2 folder and diagram names verified. R9 final package, revised cutoff, destination and delivery authorization remain. | Local team name verified |

## Course requirements and assessment

| Criterion | Faculty source and V2 outcome | Proof and status |
| --- | --- | --- |
| CO1 Requirements and documentation | The problem is incorrect reading-driven bills and poor tracking of payment and complaints. Functional delivery includes the registration-to-reading-to-bill path, payments and cases. Quality requirements cover exact paise, stable history, safe errors, repeatable setup and data integrity. | R0/R1 documented. R8 actual evidence in the intermediate report. Complete prescribed course report remains pending. |
| CO2 ER and conceptual design | Six strong entities plus METER_READING with a total identifying dependency on METER. | R1.1 finalized model and R2 inspected one-page export and native source. |
| CO3 SQL and optimization | DML, two joins, two subqueries, aggregation and actual EXPLAIN with sensible edge tests. | R5 verified all eight assessed queries across four runs. R6 plan measurement, R7 capture and R9 replay remain. |
| CO4 Normalization and schema | Document exactly seven relations with a full data dictionary and strongest provable normal form for each. | R1.1 3NF review, R2 diagrams and R3 actual metadata complete. R8 report and R9 replay remain. |
| CO5 DB–UI connectivity, CRUD, usability and error handling | Original requirement stands. The intermediate R0–R9 packet covers SQL-level CRUD. A later authorized implementation must demonstrate real database-backed Create, Read, Update, Delete and useful validation/constraint errors without additional tables. | Full CO5 remains pending beyond R9. Workbench screenshots demonstrate SQL and support CO3. |
| Overall course report conventions | Retain the full report's analysis, applicable SDG 9, database, application integration, testing, evidence, references and approved front matter. Apply the template's relevant presentation rules to the shorter intermediate PDF. | Intermediate R8. Full report and faculty-use CCA forms pending at the separate final-report gate. |

[Topic 21](../../docs/references/problem-statement.png) · [Project requirements](../../docs/references/project-requirements.png) · [CCA rubric](../../docs/references/assessment-rubric.png) · [Faculty report template](../../docs/references/dbms-report-format.pdf)

## Domain and quality checks

| ID | Requirement | R1 coverage and future verification |
| --- | --- | --- |
| VR-01 | Manage consumers and meters, including safe deletion | CONSUMER/METER ownership and status, R1-T08. R3 verified dependency protection and R5 verified disposable consumer CRUD. |
| VR-02 | Register monthly cumulative observations, enforce chronology and pin adjacent bill endpoints | R3 verified weak PK, two exact same-meter FKs, neighbor-aware write guard and immutable used readings. |
| VR-03 | Calculate exact progressive charges, preserve past applicability and prevent duplicates | R4 independently verified all 72 posted amounts and unchanged historical tariff assignments after appending the fourth schedule. R9 repeats replay checks. |
| VR-04 | Track full, partial, no payment and overdue, and prevent overpayment | R4 reconciled all payment amounts and derived statuses at the fixed reference date. R5 verified the assessed as-of rollup. |
| VR-05 | Register and resolve complaints with consistent ownership | R4 verified all 20 complaint records. R5 verified both ownership paths in the unresolved-consumer report. |
| VR-06 | Safe and repeatable MySQL operations | R3 verified transaction scope, restrictive FKs, exact V2 grants and protected schema denials. R9 exact replay remains. |
| VR-07 | Preserve implementation history and publish only authentic synthetic evidence | R5 reconfirmed all V1 artifacts, the original ZIP and all three live V1 databases. R7 and R9 review screenshot and final package provenance. |

[R1 architecture and test design](R1_SEVEN_ENTITY_ARCHITECTURE.md) · [R0 preservation](R0_REQUIREMENTS_AND_PRESERVATION.md) · [V2 milestones, time and risks](MASTER_PLAN.md) · [R5 expectations and R6 candidate](evidence/R4_EXPECTED_QUERY_RESULTS.md)
