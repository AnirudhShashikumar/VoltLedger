# V2 master plan and R0–R9 status

**10 December 2026** · **Electricity Bill Management System** · **VoltLedger**.

R0 is approved, R1 finalized, and R2–R5 are complete. Both persistent V2 schemas retain the identical R4 canonical fixture and verified R3 physical metadata. R6 is authorized and awaits the V2 test owner’s `INDEX` grant. Keep work in `v2/` and select only dedicated V2 databases for writes. [Provisioning checkpoint](evidence/R6_PROVISIONING_CHECKPOINT.md)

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
| R6 Optimization | Provisioning pending | Read-only baseline passed. The isolated test owner needs `INDEX`. After provisioning, capture before and after payment-date plans, estimated and actual access rows, parity and cleanup. [Provisioning checkpoint](evidence/R6_PROVISIONING_CHECKPOINT.md) | 0.75–1.25 h |
| R7 Workbench evidence | Pending | Capture and inspect 12 authentic Workbench screenshots on V2. Hash each and verify experiment cleanup. | 1–1.5 h |
| R8 Academic document | Pending | Reuse the prior document workflow for the editable DOCX and 15–22-page target PDF. Include the final model, verified metadata, proofs, SQL and optimization results. Inspect every exported page. | 2.5–3.5 h |
| R9 Clean replay and handoff staging | Pending | R2–R8. Build and hash the exact staged SQL; replay it on the fresh V2 replay schema. Verify metadata, seven table fingerprints, financial and query parity, natural index selection, cleanup, current V1 preservation and exactly 16 files. Review for private paths, credentials, stale model details and whitespace. | 1–1.5 h |

**Estimated R3–R9 effort is 10–15 hours.** It reflects the completed diagrams, resolved compatibility question and reuse of proven V1 workflows. The estimate excludes waits for account setup or faculty turnaround. Full application development and production-level engineering are deferred.

## Planned V2 paths and stage checks

| Purpose | Path |
| --- | --- |
| SQL, fixtures, queries, experiment and isolated verifiers | `v2/database/` |
| Internal diagrams, editable DOCX and source material | `v2/docs/diagrams/` and `v2/docs/academic/` |
| Reviewed internal SQL and verification evidence | `v2/docs/evidence/` |
| Faculty-facing package | `v2/submission-staging/T05_Electricity Bill Management System/` |

The faculty-facing directory contains `01_ER_Diagram.pdf`, `02_Relational_Schema_Diagram.pdf`, `03_Normalisation_and_Table_Descriptions.pdf`, `04_VoltLedger_Complete_SQL.sql`, and `05_Query_Output_Screenshots/` with exactly these 12 PNGs.

| Assessed query files | Optimization files |
| --- | --- |
| `Q01_INSERT.png`, `Q02_UPDATE.png`, `Q03_DELETE.png`, `Q04_JOIN_BILLING.png`, `Q05_JOIN_OUTSTANDING.png`, `Q06_SUBQUERY_CONSUMPTION.png`, `Q07_SUBQUERY_COMPLAINTS.png`, `Q08_GROUP_BY_HAVING.png` | `O01_01_EXPLAIN_BEFORE.png`, `O01_02_CREATE_INDEX.png`, `O01_03_EXPLAIN_AFTER.png`, `O01_04_RESULT_COMPARISON.png` |

The replay script assumes a connected, fresh isolated V2 schema and fails before writes if the target is protected, unexpected or populated. It includes creation, fixtures, assessed SQL, the index experiment, cleanup and verification. The clean replay must exercise the byte-identical deliverable and record exit status. Index DDL commits implicitly, so keep the experiment outside the CRUD transaction and verify cleanup independently. Put editable sources, checksums, transcripts and evidence outside the 16-file folder. [V2 coverage matrix](REQUIREMENTS_TRACEABILITY.md) · [R0 preservation](R0_REQUIREMENTS_AND_PRESERVATION.md)

## Risks and decisions to close

| ID | Risk or open decision | Closure required |
| --- | --- | --- |
| V2-RK01 | Direct tariff edits or an insertion race could invalidate historical selection. | R3 verified guarded writes and the publisher/issuer race. R4 verified unchanged historic tariff applicability and repriced all 72 bills. Repeat reconciliation in R9. |
| V2-RK02 | Full migration could differ from the compatible R1.1 test projections. | Closed in R3. Both physical catalogs matched the R2 diagram and executed CHECK set. |
| V2-RK03 | A missing boundary, first partial month or requested meter transfer falls outside the billing convention. | R1 approve the boundary and ownership policies. R3 show clear missing-reading errors and in-scope retirement behavior. |
| V2-RK04 | An incomplete payment or complaint write could overpay or misassociate a complaint. | R3 verified competing posting, state transitions, wrong-owner rejection and rollback. Application actor authentication stays deferred. |
| V2-RK05 | A 54-payment fixture may pick a table scan even after adding the index. | R5 reconfirmed one receipt on 19 November 2026 local time and the original 17 indexes. R6 measures the real plan. If scaling is needed, use deterministic measurement rows in the isolated V2 run. R9 verifies cleanup against canonical fingerprints. |
| V2-RK06 | A wrong schema, grant wildcard or Workbench connection could touch V1. | R3 verified exact escaped grants, protected schema denials and before/after V1 parity. Repeat target checks in R7/R9. |
| V2-RK07 | Full course CO5 and report requirements could be mistaken for part of the intermediate release. | R8–R9 word the packet scope precisely. Arrange a separately authorized post-R9 gate for live DB-backed CRUD/error evidence and the complete faculty-format report. |
| V2-RK08 | Revised cutoff, official delivery folder and administrative details are unconfirmed. | Faculty or project owner confirms delivery details before a handoff. Use the confirmed T05 name. R9 completes the local package and verifies file hygiene. |
| V2-RK09 | Later report figures or screenshot SQL could be too small. | R2 verified both A3 pages. R7 inspects all Workbench captures and R8 checks report figure placement and pagination. |
