# Source and evidence manifest

13 December 2026 • T05 • Batch 2 • report snapshot at 15:26 IST

Paths in the tables below are relative to v2/ except for paths beginning with ../, which start from v2/ and go to the repository root. The [application file hashes](application-snapshot.json) fix the source inspection point while parallel development continues. The [input hashes](source-hashes.tsv) identify the documentary and certified inputs. No database connection, replay or application test was executed for the report. The checks here read saved outputs.

The documentary inventory includes a contemporaneous provisioning plan. Its hash changed during parallel work after capture. It is not used as evidence of a successful connection. No later completion record or additional browser capture was available at the final check.

## Authorities and source map

| Key | Report use and evidence | Source files |
|---|---|---|
| F | All official forms, role of the faculty, topics and CCA descriptors. The supplied December format supersedes the older 34-page blueprint where different. | report/references/Final DBMS_Mini_Project_Report_Format.docx and .pdf, report/references/DBMS Mini Project - Report Preparation Checklist.pdf, ../docs/references/problem-statement.png, project-requirements.png and assessment-rubric.png |
| P | Four editable positions, T05, Batch 2 and submission dates | User brief, official form positions and report/evidence/REPORT_PERSONAL_DETAILS_CHECKLIST.md |
| R0 | Topic 21, 7-entity revision and scope | docs/R0_REQUIREMENTS_AND_PRESERVATION.md, docs/REQUIREMENTS_TRACEABILITY.md, docs/MASTER_PLAN.md, ../docs/planning/DECISION_LOG.md DL-42–54 |
| R1 | §§1–4. Ownership, identification, timing, prime attributes, no tariff FK | docs/R1_SEVEN_ENTITY_ARCHITECTURE.md, docs/evidence/R1_1_TECHNICAL_VERIFICATION.md, R1_1_MYSQL_RESULTS.tsv |
| R2 | Figs. 4.1 and 4.2. Single A3 Chen and schema exports. Nine relationships, both reading roles and XOR. | docs/diagrams/VoltLedger_V2_Chen_ER.drawio and VoltLedger_V2_Relational_Schema.drawio, docs/evidence/R2_DIAGRAM_VERIFICATION.md, staged 01_ER_Diagram.pdf and 02_Relational_Schema_Diagram.pdf |
| R3 | Tables 4.1–4.8 and §5.3. All 42 types and names derived from the replay catalogue and reconciled with the two R3 catalogues. Seven primary and six alternate keys, eight FK definitions across ten column pairs, 23 enforced checks, 17 indexes, no triggers. | database/migrations/001_initial_schema.sql, docs/evidence/R3_METADATA_SUMMARY.tsv, R3_METADATA_TEST.tsv, R3_METADATA_DEV.tsv, R3_SHOW_CREATE_TEST.tsv, R9_REPLAY_METADATA.tsv |
| R3 operations | §§2, 4.5, 5.6. Seven certified procedures, named tariff lock, meter, bill and case row locks, declines and rollback. Code at lines 248–259, 310–313, 334–344. Tables 6.1–6.3 use source test IDs. RD-13 sets up BL-01 and BL-03 using distinct meters. | database/migrations/002_guarded_operations.sql, database/tests/r3_cases.py, docs/evidence/R3_IMPLEMENTATION_VERIFICATION.md, R3_CONSTRAINT_TEST_RESULTS.tsv, R3_ISOLATED_TEST_RESULTS.tsv |
| R4 | §§4.5, 6–8 and abstract. Synthetic 300-row dataset, September bill 4, 72 charges, 288 allocations, UTC receipt cutoff and reconciliation. | database/seeds/001_demo_data.sql, verify_demo_data.py, docs/evidence/R4_SEED_VERIFICATION.md, R4_BILLING_COMPARISON.tsv, R4_SLAB_COMPARISON.tsv, R4_FINANCIAL_RECONCILIATION.tsv, R4_HISTORICAL_TARIFF.tsv |
| R5 | §§5.4, 6–7. Four executions per assessed operation. Q01–Q03 use the same owner connection. Remaining counts use the full grids. | database/queries/assessed_queries.sql, docs/evidence/R5_QUERY_EXECUTION_RESULTS.md, R5_EXECUTION_CHECKS.tsv, R5_INDEPENDENT_QUERY_COMPARISON.tsv, R5_TEST_RUN_1.tsv, R5_FIXTURE_PRESERVATION.tsv |
| R6 | §§5.4.5, 6 and 8. O01 on 19 November, 54 to 1 actual access rows. 100 × 53/54 = 98.15% rounded. The temporary index was removed. | database/optimization/O01_payment_date_range.sql, O01_create_test_index.sql, O01_drop_test_index.sql, run_o01.py, docs/evidence/R6_O01_BEFORE.txt, R6_O01_AFTER.txt, R6_O01_METRICS.tsv, R6_O01_CLEANUP.txt, R9_REPLAY_O01.tsv |
| R7 | Workbench capture identity, grid verification and hashes | docs/evidence/R7_QUERY_CAPTURE_MANIFEST.md, R7_SCREENSHOT_MANIFEST.tsv, R7_SCREENSHOT_VERIFICATION.md, R7_WORKBENCH_CHECKS.tsv, R7_ANALYTICAL_GRID_COMPARISON.tsv |
| R8 | §4.4. Paid statement projection pp. 8–10, FD tests and prime month dependencies pp. 7, 11–13, dictionaries and constraints pp. 14–21 | Staged 03_Normalisation_and_Table_Descriptions.pdf, docs/academic/VoltLedger_V2_Normalization_and_Table_Descriptions.docx, docs/evidence/R8_DOCUMENT_AUDIT.tsv, R8_DOCUMENT_VERIFICATION.md |
| R9 | Abstract, §§5–8. Replayed SQL, 126 assertions, totals, repeat refusal, result parity, preservation and intermediate faculty scope | Staged 04_Complete_SQL_Script.sql, docs/evidence/V2_FINAL_SUBMISSION_REPORT.md, R9_CONSOLIDATED_SQL_VERIFICATION.md, R9_FINAL_FACULTY_AUDIT.tsv, R9_FINAL_ARTIFACT_MANIFEST.tsv, R9_REPLAY_EXECUTION.txt, R9_REPLAY_ASSERTIONS.tsv, R9_REPLAY_QUERY_COMPARISON.tsv, R9_REPLAY_FINGERPRINTS.tsv, R9_REPLAY_FINANCIAL_RECONCILIATION.tsv |
| A | §§1–3, §§5.2, 5.5 and Chapters 6–8. M7.0 scope, p95 target, original identity proposal and M7.1 completion | docs/application/APPLICATION_REQUIREMENTS.md, APPLICATION_ARCHITECTURE.md, APPLICATION_ACADEMIC_TRACEABILITY.md, APPLICATION_DECISION_LOG.md, APPLICATION_MASTER_PLAN.md, DATABASE_INTEGRATION_PLAN.md, AUTHENTICATION_DECISION.md, M7_0_BASELINE_AUDIT.md, M7_1_COMPLETION_REPORT.md, evidence/M7_1_VERIFICATION.json |
| A tests | M7.1 40 Vitest passes and three Playwright checks including rejected startup. U1 is unexpected schema, U2 defaults, U3 cross-mode isolation. Fig. 7.1 is the historical smoke capture. | app/tests/unit/database-target.test.ts, environment.test.ts, app/tests/e2e/smoke.spec.ts, app/test-results/smoke-production-smoke-pag-d0390-yles-and-clean-browser-logs/smoke.png, frozen copy report/assets/smoke.png |
| A source | Current in-progress evidence of mysql2 pools, identity checks, separate local registry, scrypt, sessions, activation, dashboard, consumer CRUD handlers and error mapping. These changes postdate M7.1 tests. | app/package.json, app/tsconfig.json, app/components.json, app/src/app/{page.tsx,actions.ts,login/page.tsx,activate/page.tsx,api/health/route.ts,workspace/page.tsx,workspace/[area]/page.tsx}, app/src/components/{charts,ledger-forms}.tsx, app/src/server/{config/environment,auth/registry,auth/session,db/client,operations/read,operations/write}.ts and app/database/001_app_operations.sql |
| H | Tables 2.1–2.2. On 13 December, sysctl hw.model machdep.cpu.brand_string hw.memsize returned Mac17,3, Apple M5 and 17179869184 bytes. sw_vers returned 27.2.1 build 26B131. mysql --version returned 8.4.13. Workbench CFBundleShortVersionString was 26.10.0. | Host inspection, M7_1_COMPLETION_REPORT.md for free space at capture and tested tools, app/package.json and package-lock.json for pins. No minimum is claimed. |
| D | Figs. 3.1–3.4, design projections informed by A and R3 | report/scripts/art.py, editable drawing code. Vector originals report/diagrams/3.1.pdf through 3.4.pdf and high-resolution PNGs under report/assets |
| C | Outstanding workflow tests and captures | report/evidence/REPORT_PENDING_APPLICATION_EVIDENCE.md |
| V | Navigation, page and layout audit | report/scripts/check.py, verify.py, report/evidence/REPORT_RENDER_VERIFICATION.md |

## Query and screenshot inventory

Staged paths start at `v2/submission-staging/T05_Electricity Bill Management System/`. Each PNG below is from its `05_Query_Output_Screenshots/` directory. Files are copied intact into report/assets. Word crops select panels, without changing pixel values. Wide figures show the same rows in two horizontal portions. Displayed result samples do not replace whole-grid checks.

| ID and page | SQL source under database/ | Figure and original PNG | Verification |
|---|---|---|---|
| Q01 p. 19 | queries/Q01_INSERT.sql | 5.1 Q01_INSERT.png | One ACTIVE profile |
| Q02 p. 19 | queries/Q02_UPDATE.sql | 5.2 Q02_UPDATE.png | One contact changed |
| Q03 p. 20 | queries/Q03_DELETE.sql | 5.3 Q03_DELETE.png | One deleted, no match after rollback |
| Q04 p. 21 | queries/Q04_JOIN_BILLING.sql | 5.4 Q04_JOIN_BILLING.png | 72 bills |
| Q05 p. 22 | queries/Q05_JOIN_OUTSTANDING.sql | 5.5 Q05_JOIN_OUTSTANDING.png | 39 outstanding, 30 overdue |
| Q06 p. 23 | queries/Q06_SUBQUERY_CONSUMPTION.sql | 5.6 Q06_SUBQUERY_CONSUMPTION.png | 11 above mean |
| Q07 p. 24 | queries/Q07_SUBQUERY_COMPLAINTS.sql | 5.7 Q07_SUBQUERY_COMPLAINTS.png | Nine consumers |
| Q08 p. 24 | queries/Q08_GROUP_BY_HAVING.sql | 5.8 Q08_GROUP_BY_HAVING.png | Four above 500 kWh |
| O01 p. 25 | optimization/O01_payment_date_range.sql and run_o01.py | 5.9 O01_01_EXPLAIN_BEFORE.png | ALL |
| O01 p. 25 | optimization/O01_create_test_index.sql | 5.10 O01_02_CREATE_INDEX.png | Temporary posted_at index |
| O01 p. 25 | Same query and EXPLAIN | 5.11 O01_03_EXPLAIN_AFTER.png | range |
| O01 p. 25 | Same aggregate, then optimization/O01_drop_test_index.sql | 5.12 O01_04_RESULT_COMPARISON.png | One matching receipt for INR 3,024.83. Cleanup separately verified in R6 |

## Bibliography crosswalk

B1–B8 correspond to references [1]–[8] in the report. Consulted on 13 December 2026. The book site confirms authors, edition, publisher and release year. Technical documentation supports concepts. The version and execution claims come from the local evidence above.

1. [Database System Concepts, seventh edition](https://www.db-book.com/) — relational theory and normal forms.
2. [UN Goal 9](https://sdgs.un.org/goals/goal9) — infrastructure relevance.
3. [MySQL 8.4 foreign key constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) — InnoDB referential actions.
4. [Next.js App Router](https://nextjs.org/docs/app) — routing.
5. [React Quick Start](https://react.dev/learn) — components.
6. [TypeScript strict](https://www.typescriptlang.org/tsconfig/strict.html) — type checking.
7. [MySQL EXPLAIN](https://dev.mysql.com/doc/refman/8.4/en/explain.html) — estimates and actual iterators.
8. [InnoDB locking reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) — FOR UPDATE.
