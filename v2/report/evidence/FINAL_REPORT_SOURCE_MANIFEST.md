# Sources and release selection

**Electricity Bill Management System · T05 · 14 December 2026**

Selected release **Project APEX**, verified for an isolated local demonstration. No Signature release report, handoff or certified capture set was present on the final check. This selection follows the dated release evidence, not the unchanged application package number. The original V2 report describes the earlier release. The application tree is a working copy with pre-existing changes. This review makes no assertion that a clean Git revision exactly reproduces that tree.

The [input inventory](../build/final/inputs.tsv) records 217 file paths, byte counts and SHA-256 hashes. Paths in registers start at `v2/report/`. The [figure and table register](FINAL_REPORT_FIGURE_TABLE_MANIFEST.tsv) gives the actual indices, primary basis for each table, source hashes, dates and embedded asset hashes. The asset hash for a table covers its serialised Word XML. A date for a derived table refers to compilation. Native PNG and JPEG records retain their own capture dates.

## Authorities and decisions

| Authority | Use and verification |
|---|---|
| [Checklist](../references/DBMS%20Mini%20Project%20-%20Report%20Preparation%20Checklist.pdf) | All four pages. Page-by-page extraction and 58-item matrix. |
| [Faculty Word template](../references/Final%20DBMS_Mini_Project_Report_Format.docx) | Base package, two institutional logos, forms, rubric, marks, blanks, chapter structure and department text. |
| [Faculty reference PDF](../references/Final%20DBMS_Mini_Project_Report_Format.pdf) | 33 pages including removable directions. Inspected against the Word sequence. All three originals in Downloads match the reference copies by hash. |
| Topic 21 and rubric | Project root docs/references/problem-statement.png, project-requirements.png and assessment-rubric.png. Official title, T05, Batch 2 and roster policy follow owner instructions. |
| Prior correction copy | Earlier DOCX and PDF retained under output. Both match REPORT_COMPLETION_REPORT.md. Their implementation status was superseded. No owner-filled roster or faculty correction found. |

The template controls the chapter names, even where the brief uses a shorter heading. It places the certificate before the CCA forms. The unsigned certificate notice keeps preprinted approval wording conditional. The cover is unnumbered. Navigation expands to accommodate 40 figures. The 35-page budget includes references and the departmental appendix. The whole certified DDL and all eight query modules fit. Technical listings omit comments and reflow whitespace. The two monthly references, programme wording, marks and student table structures remain intact.

## Certified data and evidence

| Source area under v2 | Actual basis |
|---|---|
| R0–R1 | docs/R0_REQUIREMENTS_AND_PRESERVATION.md, docs/R1_SEVEN_ENTITY_ARCHITECTURE.md, docs/database/KEYS_AND_CONSTRAINTS.md and R1_1 probes. |
| R2 | docs/diagrams/VoltLedger_V2_Chen_ER.drawio and VoltLedger_V2_Relational_Schema.drawio. Certified 01 and 02 PDF exports dated 9 December. |
| R3 | database/migrations/001_initial_schema.sql, 002_guarded_operations.sql, docs/database/DATA_DICTIONARY.md and R3 metadata and constraint outcomes. |
| R4 | database/seeds/001_demo_data.sql and R4_BILLING_COMPARISON.tsv, R4_SLAB_COMPARISON.tsv, R4_SEED_VERIFICATION.md. |
| R5–R6 | database/queries/assessed_queries.sql and Q01–08 modules, database/optimization/O01*.sql, R5 execution and R6 plan evidence. |
| R7 | [Workbench report](../../docs/evidence/R7_SCREENSHOT_VERIFICATION.md), manifest, query grids and twelve original 10 December screenshots under staging. |
| R8 | docs/academic/VoltLedger_V2_Normalization_and_Table_Descriptions.docx, certified 03 PDF and R8 audit. Paid projection and month dependency proof. |
| R9 | [Final database report](../../docs/evidence/V2_FINAL_SUBMISSION_REPORT.md), R9_FINAL_FACULTY_AUDIT.tsv, [artifact manifest](../../docs/evidence/R9_FINAL_ARTIFACT_MANIFEST.tsv), replay grid, O01, assertions and financial evidence. Staging folder T05_Electricity Bill Management System includes 04_Complete_SQL_Script.sql. The database audit is distinct from faculty acceptance of this report. |

## Application and report capture

The [original release](../../docs/application/VOLTLEDGER_FINAL_RELEASE_REPORT.md) and [handoff](../../docs/application/evidence/final/REPORT_APPLICATION_HANDOFF.md) were checked against the [APEX release](../../docs/application/apex/APEX_FINAL_RELEASE_REPORT.md) and [handoff](../../docs/application/evidence/apex/APEX_REPORT_HANDOFF.md). The input register includes the APEX feature matrix, academic traceability, design, security, accessibility, performance, visual review, demo and viva guides. Verification used the public routes, role workspaces, server database client, operation modules, app-only SQL, Vitest, SQL and Playwright definitions plus retained run evidence. Sources include package.json and package-lock.json. M7.1 supplies historical free storage only. The earlier host manifest and current app bundle version checks support Table 2.2.

The [capture manifest](../../docs/application/evidence/apex/screens/manifest.json) covers 29 original browser captures. Twenty-one appear in the report. The browser suite ran against separate synthetic records. The two generated financial PDFs are evidence for the download workflow. No application test ran during report compilation.

**Figure 7.22** uses a [new Workbench capture](../assets/final/Workbench-catalog.jpg) of the already-open test schema on 14 December. The original application [catalogue note](../../docs/application/evidence/final/WORKBENCH_CATALOG.md) documented a thumbnail-only capture. Raising the actual Workbench window and switching its presentation recovered the full image. It shows the existing expanded tree, metadata SELECT and seven-row result without another SQL execution. The original 2940 × 1846 JPEG was transferred byte-for-byte through a local text encoding, with 346,700 bytes and Adler-32 4209693102 checked before and after transfer. Its SHA-256 is recorded in the figure register. This is a separate report capture, outside the twelve certified query images. No credential files, session records or invitation values were needed.

## Bibliography

B1–B8 correspond to references [1]–[8] in the report. Consulted on 13 December 2026. The book site confirms authors, edition, publisher and release year. Technical documentation supports concepts. The version and execution claims come from the local evidence above.

1. [Database System Concepts, seventh edition](https://www.db-book.com/) — relational theory and normal forms.
2. [UN Goal 9](https://sdgs.un.org/goals/goal9) — infrastructure relevance.
3. [MySQL 8.4 foreign key constraints](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) — InnoDB referential actions.
4. [Next.js App Router](https://nextjs.org/docs/app) — routing.
5. [React Quick Start](https://react.dev/learn) — components.
6. [TypeScript strict](https://www.typescriptlang.org/tsconfig/strict.html) — type checking.
7. [MySQL EXPLAIN](https://dev.mysql.com/doc/refman/8.4/en/explain.html) — estimates and actual iterators.
8. [InnoDB locking reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) — FOR UPDATE.

## Reproduction

Use a separate local copy for a rebuild after editing personal fields. The generation path targets the two fixed filenames. From v2/report, run `sh scripts/final/render.sh` using the bundled Python environment, Times New Roman, the system font paths and the LibreOffice soffice override. The build uses the three references, the retained database assets, the new catalogue JPEG and the unchanged project inputs. It needs no live database or application. Review new page images before replacing scripts/final/reviewed-pages.sha256 if rendering changes. The audit script rejects changed page hashes. DOCX package timestamps and PDF metadata can change file hashes across builds.
