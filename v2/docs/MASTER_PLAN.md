# V2 master plan and R0–R9 status

**11 December 2026** · **Electricity Bill Management System** · **VoltLedger**.

R0 is approved, R1 finalized, and R2–R9 are complete. Both persistent V2 schemas and the isolated replay retain the identical R4 canonical fixture and verified R3 physical metadata. The local intermediate package is verified. The revised cutoff and official Drive destination remain handoff items. [Final certification](evidence/V2_FINAL_SUBMISSION_REPORT.md)

## Milestones and exit checks

| Gate | Status | Scope, dependencies and exit check | Estimated work |
| --- | --- | --- | ---: |
| R0 Requirements and preservation | Approved | Preserved V1 and reconciled faculty scope. [R0 review](R0_REQUIREMENTS_AND_PRESERVATION.md) | Complete |
| R1 Conceptual and logical redesign | Finalized | Seven entities and tables, Chen relationships, the weak key, complete dictionary, tariff selection, 3NF, FDs, guard plan and test cases. [R1 architecture](R1_SEVEN_ENTITY_ARCHITECTURE.md) | Complete |
| R1.1 Focused technical checks | Complete | Verified the stored closing date, FK endpoints, indexes, DECIMAL billing, complaint context and dependency model. [Technical verification](evidence/R1_1_TECHNICAL_VERIFICATION.md) | Complete |
| R2 Database drawings | Complete | Exported two single-page landscape A3 vector PDFs from editable draw.io sources. Both passed visual and structural review. [R2 verification](evidence/R2_DIAGRAM_VERIFICATION.md) | Complete |
| R3 MySQL migration and guarded writes | Complete | Applied test before development. Both catalogs match the seven-table model. Scoped grants, actual metadata, 138 checks and fixture cleanup passed. [R3 verification](evidence/R3_IMPLEMENTATION_VERIFICATION.md) | Complete |
| R4 Fixture and reconciliation | Complete | Loaded 300 canonical rows in each V2 schema, including 72 bills across three months. Independent repricing, repeating the load guard, historical append, exact snapshots and V1 preservation passed. [R4 verification](evidence/R4_SEED_VERIFICATION.md) | Complete |
| R5 Assessed SQL | Complete | All eight queries passed twice on test and twice on development. Independent full-grid comparison, CRUD rollback, fixture and V1 preservation passed. The screenshot manifest is ready for R7. [R5 verification](evidence/R5_QUERY_EXECUTION_RESULTS.md) | Complete |
| R6 Optimization | Complete | MySQL selected the visible trial date index on the original 54-payment test fixture. Actual access rows fell from 54 to 1, results matched, and cleanup restored the R3 catalog. [R6 verification](evidence/R6_OPTIMIZATION_RESULTS.md) | Complete |
| R7 Workbench evidence | Complete | Captured, reviewed and hashed all 12 live Workbench PNGs. The R7 checkpoint staged 14 artifacts. CRUD rollback, trial-index removal, exact fingerprints and V1 preservation passed. [R7 verification](evidence/R7_SCREENSHOT_VERIFICATION.md) | Complete |
| R8 Academic document | Complete | Staged the reviewed 24-page PDF and retained the editable DOCX internally. Verified seven 3NF proofs, 42 columns, 13 candidate keys, eight FKs, 23 CHECKs, execution figures and all 24 pages. V2 staging now has 15 artifacts. [R8 verification](evidence/R8_DOCUMENT_VERIFICATION.md) | Complete |
| R9 Clean replay and handoff staging | Complete | Exact staged SQL exited 0. All 126 assertions passed, all candidate keys and data fingerprints matched, and the repeat stopped before writes. All 16 artifacts and the independently extracted ZIP passed certification. [R9 verification](evidence/R9_CONSOLIDATED_SQL_VERIFICATION.md) | Complete |

**Estimated R3–R9 effort is 10–15 hours.** It reflects the completed diagrams, resolved compatibility question and reuse of proven V1 workflows. The estimate excludes waits for account setup or faculty turnaround. Full application development and production-level engineering are deferred.

## Planned V2 paths and stage checks

| Purpose | Path |
| --- | --- |
| SQL, fixtures, queries, experiment and isolated verifiers | `v2/database/` |
| Internal diagrams, editable DOCX and source material | `v2/docs/diagrams/` and `v2/docs/academic/` |
| Reviewed internal SQL and verification evidence | `v2/docs/evidence/` |
| Faculty-facing package | `v2/submission-staging/T05_Electricity Bill Management System/` |

The faculty-facing directory contains `01_ER_Diagram.pdf`, `02_Relational_Schema_Diagram.pdf`, `03_Normalisation_and_Table_Descriptions.pdf`, `04_Complete_SQL_Script.sql` and `05_Query_Output_Screenshots/` with exactly these 12 PNGs.

| Assessed query files | Optimization files |
| --- | --- |
| `Q01_INSERT.png`, `Q02_UPDATE.png`, `Q03_DELETE.png`, `Q04_JOIN_BILLING.png`, `Q05_JOIN_OUTSTANDING.png`, `Q06_SUBQUERY_CONSUMPTION.png`, `Q07_SUBQUERY_COMPLAINTS.png`, `Q08_GROUP_BY_HAVING.png` | `O01_01_EXPLAIN_BEFORE.png`, `O01_02_CREATE_INDEX.png`, `O01_03_EXPLAIN_AFTER.png`, `O01_04_RESULT_COMPARISON.png` |

The replay script assumes a connected, fresh isolated V2 schema and fails before writes if the target is protected, unexpected or populated. It includes creation, fixtures, assessed SQL, the index experiment, cleanup and verification. The clean replay must exercise the byte-identical deliverable and record exit status. Index DDL commits implicitly, so keep the experiment outside the CRUD transaction and verify cleanup independently. Put editable sources, checksums, transcripts and evidence outside the 16-file folder. [V2 coverage matrix](REQUIREMENTS_TRACEABILITY.md) · [R0 preservation](R0_REQUIREMENTS_AND_PRESERVATION.md)

## Risks and decisions to close

| ID | Risk or open decision | Closure required |
| --- | --- | --- |
| V2-RK01 | Direct tariff edits or an insertion race could invalidate historical selection. | R3 verified guarded writes and the publisher/issuer race. R9 repeated the historical append and independently repriced all 72 bills. |
| V2-RK02 | Full migration could differ from the compatible R1.1 test projections. | Closed in R3. Both physical catalogs matched the R2 diagram and executed CHECK set. |
| V2-RK03 | A missing boundary, first partial month or requested meter transfer falls outside the billing convention. | R1 approve the boundary and ownership policies. R3 show clear missing-reading errors and in-scope retirement behavior. |
| V2-RK04 | An incomplete payment or complaint write could overpay or misassociate a complaint. | R3 verified competing posting, state transitions, wrong-owner rejection and rollback. Application actor authentication stays deferred. |
| V2-RK05 | A 54-payment fixture may pick a table scan even after adding the index. | R9 matched the R6 natural range plan and verified cleanup against the original catalog and canonical fingerprints. |
| V2-RK06 | A wrong schema, grant wildcard or Workbench connection could touch V1. | R9 verified the replay identity, exact grants and all five protected-schema access denials. The populated replay rejected a repeat before writes, and the original V1 and V2 environments passed preservation. |
| V2-RK07 | Full course CO5 and report requirements could be mistaken for part of the intermediate release. | The final certification covers the database-only intermediate notice. Live DB-backed application evidence and the complete faculty-format course report have separate gates. |
| V2-RK08 | Revised cutoff and official delivery folder are unconfirmed. | The T05 local folder and ZIP passed certification. Faculty or project owner confirms the revised cutoff and official Drive link before authorized delivery. |
| V2-RK09 | Later report figures or screenshot SQL could be too small. | R2 verified both A3 pages, R7 inspected all 12 full-resolution Workbench captures and R8 inspected the 24 A4 document pages. The R8 report references both full-resolution diagrams. |
| V2-RK10 | A student roster, USNs and a guide name are missing from the authoritative project records. | The R8 cover uses the verified team and course details. Confirm individual details with faculty or the project owner before they are needed for the full course report or official submission forms. |
