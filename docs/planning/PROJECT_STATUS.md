# Project status

## V2 faculty revision

- **9 December 2026** — Faculty's seven-entity maximum recorded. The project owner authorized R0 and R1 with approval required at the end of R1.
- **R0** — Approved. The 16 V1 deliverables again matched HEAD, the T05 folder, its ZIP and the recorded D9 hashes. [Preservation review](../../v2/docs/R0_REQUIREMENTS_AND_PRESERVATION.md)
- **R1/R1.1** — Conditional approval checks closed. A disposable MySQL 8.4.13 instance verified the generated closing date, both same-meter composite FK roles and selected tariff, payment and complaint facts. The finalized design has seven entities, seven tables, 42 columns and eight FKs. [R1 architecture](../../v2/docs/R1_SEVEN_ENTITY_ARCHITECTURE.md) · [R1.1 verification](../../v2/docs/evidence/R1_1_TECHNICAL_VERIFICATION.md)
- **R2** — Complete. Both single-page A3 vector PDFs passed visual and structural review and are in V2 T05 staging. Native sources are separate. R3 was approved for implementation. [R2 verification](../../v2/docs/evidence/R2_DIAGRAM_VERIFICATION.md) · [V2 milestones](../../v2/docs/MASTER_PLAN.md)
- **R3** — Complete. Apply order was V2 test, 138 passing checks and fixture cleanup, then V2 development. Both persistent MySQL 8.4.13 schemas have byte-matching metadata, seven tables, 42 columns and eight FKs. [R3 verification](../../v2/docs/evidence/R3_IMPLEMENTATION_VERIFICATION.md)
- **R4** — Complete. The same deterministic 300-row fixture occupies both V2 schemas. All 72 bills and 126 assertions per snapshot passed, historic selection stayed unchanged and repeat loads were refused. The 16 V1 submission files, original ZIP and three V1 databases were preserved. [R4 verification](../../v2/docs/evidence/R4_SEED_VERIFICATION.md)
- **R5** — Complete. All 32 executions passed in two test runs followed by two development runs. The independent comparison found zero differences. CRUD rolled back, R3 metadata and canonical fingerprints matched, and V1 preservation passed. The query guide and R7 capture manifest are ready. [R5 verification](../../v2/docs/evidence/R5_QUERY_EXECUTION_RESULTS.md)
- **R6** — Complete. On the isolated test schema, the trial date index changed access from a table scan to a natural range scan and reduced actual access rows from 54 to 1. Both queries returned one receipt and INR 3,024.83. The index was removed, V2 metadata and fingerprints matched, and V1 preservation passed. [R6 verification](../../v2/docs/evidence/R6_OPTIMIZATION_RESULTS.md)
- **R7** — Complete and approved. All 12 genuine Workbench PNGs passed visual inspection and are staged alongside the two original R2 PDFs. All 135 analytical result rows matched R5. CRUD rollback, index removal and V1/V2 preservation passed. [R7 verification](../../v2/docs/evidence/R7_SCREENSHOT_VERIFICATION.md) · [Image inventory](../../v2/docs/evidence/R7_SCREENSHOT_MANIFEST.tsv)
- **R8** — Complete and approved. The 24-page normalization and table descriptions PDF passed visual and technical review. The editable DOCX is retained in V2 documentation, and V1 and V2 preservation passed. [R8 verification](../../v2/docs/evidence/R8_DOCUMENT_VERIFICATION.md)
- **R9** — Complete. The exact staged SQL passed the isolated MySQL replay, 126 assertions passed, and the populated replay rejected a repeat before writes. All 16 artifacts passed the faculty and package audits, and independent extraction matched the final V2 ZIP. The revised cutoff and official Drive destination remain administrative handoff items. [Final certification](../../v2/docs/evidence/V2_FINAL_SUBMISSION_REPORT.md)

## V1 status at the D9 checkpoint

- **Date** — 6 December 2026
- **M0** — Documentation and context initialization complete and approved.
- **M1** — Requirements and business rule documentation complete and approved.
- **M2** — Conceptual design and Chen model verification complete.
- **M3** — Logical relational design and normalization complete.
- **D0** — Intermediate faculty submission planning complete for Monday, 7 December 2026.
- **D1** — Native draw.io diagrams generated, opened, exported and verified. Both PDFs are in local submission staging.
- **D2** — Complete. The approved initial migration ran in isolated test and development. Metadata matched and all 58 isolated constraint cases passed.
- **D4** — Complete. The deterministic fixture loaded in test and development. Both contain 532 matching rows, with zero integrity violations.
- **D5** — Complete. Eight assessed statements passed two runs in each schema, and all 13 fixture fingerprints matched D4 afterward.
- **D6** — Complete. O01 selected the experimental payment-date index naturally. The access iterator went from 32 rows to two, and the financial result matched. The test index was removed after capture.
- **D7** — Complete. Twelve authentic Workbench PNGs passed visual review and are staged. Both schemas passed D2 and D4 integrity checks after capture.
- **D8** — Complete. The 29-page normalization and table descriptions PDF is staged, and the editable DOCX and A1–A8 page crosswalk are verified.
- **D9** — Complete. The checksum-matched SQL passed the isolated replay, and the 16-file intermediate database package is technically ready.
- **Next action** — Confirm the team number, exact faculty cutoff and official Drive location for the administrative handoff.

## Verified during M0

| Check | Observed result |
| --- | --- |
| Faculty references | Viewed the topic statement, requirements and assessment PNGs at their original paths. Extracted text and inspected rendered pages for all 34 physical pages of the report-format PDF, including the blank appendix continuation on p. 32. All named faculty references were accessible. |
| Existing Workbench evidence | Visually inspected the supplied local screenshot. It shows a successful 8.4.13 server query and a local authenticated session, port 3306, InnoDB and bind address 127.0.0.1 at capture time. |
| Read-only environment checks | Darwin ARM64, Node.js v24.14.1, npm 11.11.0, Git 2.54.0, Homebrew 7.0.19, Homebrew MySQL client 8.4.13, MySQL Workbench 26.10.0 and a running `mysqld` listener on 127.0.0.1:3306. The server query result is from the existing image. |
| Repository at entry | Git worktree on unborn `main`, with the ignore file and original references/evidence present. The database, documentation and script directories were already laid out, with no visible implementation files. |
| Repository during M0 | The worktree later showed local `main` and the local `origin/main` tracking ref at `a820421`. This appeared independently of M0 commands. M0 did not run a commit, push or fetch. A local tracking ref records local Git state. |
| Documentation checks | Checked all eleven requested files, 50 local Markdown links, 16 milestone sections, five rubric components with 19 traceability rows, 18 SQL plan entries and 43 planned test cases. `git diff --check` and a direct check of the Markdown files cover tracked and untracked content. An independent decimal calculation confirmed the ₹1,825 illustrative total. |
| Reference preservation | SHA-256 verification matched the five original files read at entry. No reference or environment evidence bytes changed. |

The initial brief also reports that `caching_sha2_password` is in use, password-validation policy is MEDIUM, anonymous users are removed, remote root is disabled and passwordless root access is rejected. Treat these as previously reported setup facts. M0 did not log in to MySQL, repeat authentication or privilege checks, or query live server variables. The brief and screenshot identify the server as Homebrew-based. The listener check verifies live process and address. A separate `brew list --versions` check was restricted by a Homebrew cache sandbox error, so it supplies no additional confirmation.

## M0 acceptance

- [x] Read the project brief and inspected all five named files.
- [x] Preserved original reference and evidence files.
- [x] Created all eleven requested planning and workspace Markdown files.
- [x] Extracted faculty obligations and optional items, rubric criteria and rating levels, and template instructions and inconsistencies.
- [x] Linked all rubric criteria to plans, evidence, demo steps and acceptance checks.
- [x] Reviewed Git ignore coverage and recorded follow-up proposals.
- [x] Stayed within documentation and read-only verification scope.
- [x] Stopped at the approval gate for M1.

## M0 baseline and open issues at that milestone

Application scaffolding, schema and migration scripts, runtime accounts, routines, seed data, tests, screens, benchmarks and academic marks remain pending. The [master plan](PROJECT_MASTER_PLAN.md) gives the verification and evidence gate for each milestone.

M0 identified [business assumptions](DECISION_LOG.md#confirmation-queue) for M1, including billing periods, tariff cutoffs, money precision, reading corrections, meter lifecycle, safe deletion and payment and complaint rules. Report release requires faculty confirmation of team details, template pagination and end-matter treatment. Implementation gates decide dependency versions and privilege evidence.

## Git ignore review

Existing rules protect `.env` and `.env.*`, with a deliberate exception for `.env.example`, and ignore private key patterns, log and test output, Next.js/dependency output, macOS clutter, `*.sql.gz` and `database/backups/`. The originals remain visible to Git. Sample checks used `git check-ignore -v -n --stdin`.

Proposed follow-up patterns are `.my.cnf`, `.mylogin.cnf`, `*.p12`, `*.pfx` and the agreed export locations or archive patterns for local private database dumps, for example `*.sql.zip`. A plain `database/dump.sql` currently falls through, so use `database/backups/` for private dumps or approve an exact path rule. Keep general `*.sql` visible for migrations, fixtures and query demonstrations. Maintain a placeholder-only environment example. If signed or personally identifying report artifacts are needed, keep them in an approved private submission location.

The ignore file was reviewed and is unchanged by M0.

## Original reference fingerprints

| Source | SHA-256 |
| --- | --- |
| [Problem statement](../references/problem-statement.png) | `581dbf021b6d38d9af9e0671c644cba5a656aebe3cdd06e8447bc7dc5553514e` |
| [Project requirements](../references/project-requirements.png) | `d93a536628f915e3998f6f572976ef19e8e6089dc416d6784b07f3c2d9049176` |
| [Assessment rubric](../references/assessment-rubric.png) | `55eceafd1d0c81eb6b322dc703add5bf80ca054f4f7c4129d4e29a69a59e7eac` |
| [Report format](../references/dbms-report-format.pdf) | `13585e1bb5824db03a2d22e3196290ba1633a91f11b48f81beef1f589936488f` |
| [Workbench evidence](../evidence/environment/mysql-workbench-verification.png) | `084b9d2cb7bb911ed26622c69441cd752d91769f364b5cc6c241c688af9528e1` |

## M1 handoff and acceptance

- **Authorization** — The user's M1 brief approved M0 and authorized requirements and business rules only.
- **Entry worktree** — Clean on `main` at `03af51e`, one commit ahead of the local `origin/main` tracking ref.
- **Handoff** — The later user brief approved M1 and authorized M2.

- [x] Reviewed the existing planning baseline and original faculty sources.
- [x] Established 17 functional requirements, 11 non-functional requirements, 17 business-rule entries, 16 use cases and 35 planned acceptance scenarios.
- [x] Linked all 12 mandatory academic obligations to the contract or their later evidence gates. Drafted Chapters 1 and 2 under the exact faculty template headings.
- [x] Checked 96 unique requirement, business rule, workflow and acceptance IDs and 131 local links. Reviewed authorization, complaint transitions and deletion rules, and recorded M0 assumption dispositions.
- [x] Independently checked 14 supplied integer totals, eight illustrative fractional totals and one configurable two-line rounding case. These are reference arithmetic checks. Product test execution and measurements remain pending.
- [x] Verified original reference fingerprints, checked the documentation diff and confirmed M1 introduced no application code, schema, migrations or database actions. No M1 commit or push was run.

**Contract:** [SRS](SOFTWARE_REQUIREMENTS_SPECIFICATION.md), [business rules](BUSINESS_RULES.md), [permissions](ROLE_PERMISSION_MATRIX.md), [use cases](USE_CASE_SPECIFICATION.md), [scope](SCOPE_AND_LIMITATIONS.md), [billing](../database/BILLING_SPECIFICATION.md), [data lifecycle](../database/DATA_LIFECYCLE_POLICY.md), [acceptance cases](../testing/REQUIREMENTS_ACCEPTANCE_CASES.md), [Chapter 1](../academic/CHAPTER_01_INTRODUCTION.md) and [Chapter 2](../academic/CHAPTER_02_REQUIREMENT_SPECIFICATION.md).

M2 should model the contract with conceptual cardinalities and participation for ownership, baseline and closing inputs, tariff version applicability, charges, payments, receipts, and complaint events. Keep physical design and enforcement choices for later milestones. [Open technical and academic decisions](DECISION_LOG.md#open-decisions-at-m1-close).

## M2 handoff and acceptance

- **Authorization** — The user approved M0 and M1 and authorized conceptual database design only.
- **Entry worktree** — Clean on local `main` at `9b85968`, with the local `origin/main` tracking ref at the same commit.
- **Model** — 13 entities (nine strong, four weak), including two supporting security entities, 22 named relationships and 22 nonlocal constraints.
- **Next gate** — Explicit approval for M3. Begin with entity, weak identifier and relationship mapping. Validate conceptual candidate keys and derive functional dependencies before normalization. Treat conditional participation, optional exclusive complaint context, historical descriptors and issued monetary facts explicitly.

### M2 quality gate

- [x] Reviewed original faculty references and the approved M1 requirements. Traced persistent requirements to justified conceptual types.
- [x] Verified chosen identifiers, both bounds at each relationship, four identifying relationships, separate opening and closing roles, tariff and line provenance, payment authority and complaint ownership.
- [x] Completed 23 conceptual walkthroughs and reviewed conditional constraints. Database and application execution remain pending.
- [x] Regenerated six Chen SVGs and two PNG exports. Inspected the four relationship panels, report-scale overview and all attribute panels for readability.
- [x] Verified 195 local links, five source fingerprints and clean documentation whitespace checks. All 96 M1 requirement, business rule, use case and acceptance IDs are represented in traceability. No commit or push was run.

The [model](../database/CONCEPTUAL_DATA_MODEL.md), [complete Chen diagram](../database/diagrams/voltledger-chen-complete.svg), [conceptual validation](../database/CONCEPTUAL_MODEL_VALIDATION.md) and [Chapter 4 draft](../academic/CHAPTER_04_CONCEPTUAL_DESIGN.md) are available for review. [M2 design decisions](DECISION_LOG.md#m2-conceptual-decisions) record explicit refinements to how M1 facts are represented; the approved M1 operations remain the same.

## M3 acceptance and M4 handoff

- **Authorization** — M0/M1 approved, conditional M2 review closed in M3, and M3 authorized for logical design only.
- **Entry worktree** — main at 9b85968, with M2 artifacts present as existing working-tree changes. Those conceptual artifacts remain intact.
- **Outcome** — 13 relations, 88 proposed columns, 30 unconditional candidate keys, 21 proposed FK definitions, all 22 conceptual relationships mapped, and all 22 conceptual constraints assigned enforcement and a later verification gate.
- **Next gate** — Explicit approval for M4. Follow the [implementation sequence](../database/SCHEMA_IMPLEMENTATION_PLAN.md), starting with isolated privileges and capability checks for functional UQ, CHECK and FK metadata.

- [x] Reinspected all 13 Chen entity maps, 22 relationships, 22 constraints and 23 M2 scenarios. Both input roles and the labelled overview checked. No conceptual diagram corrections were necessary.
- [x] Assessed all base relations through 3NF under the documented FD basis and evaluated BCNF. Reviewed the worked UNF-to-3NF split and atomically scoped invariants.
- [x] Walked through 32 logical scenarios. Checked key membership, optional branch shapes, historical retention, exact decimal capacity and due-date arithmetic offline.
- [x] Verified relational SVG/PNG exports and editable source, Chapter 4, five source fingerprints, 265 local documentation links and whitespace. No application implementation, database execution, commit or push occurred.

See [logical schema](../database/RELATIONAL_SCHEMA.md), [relational validation](../database/RELATIONAL_MODEL_VALIDATION.md), [Chapter 4 draft](../academic/CHAPTER_04_DATABASE_DESIGN.md) and [M3 design decisions](DECISION_LOG.md#m3-relational-decisions).

## D0 intermediate submission baseline

- **Authorization and status at D0** — D0 complete. D1–D9 awaited approval at that checkpoint.
- **Deadline** — Monday, 7 December 2026. Exact cutoff/timezone, team number and official Drive URL are pending. Use Asia/Kolkata for internal planning.
- **Entry repository** — Clean main, aligned with local origin/main at 39cc878. Original references, baseline Workbench screenshot and approved M0–M3 design retained.
- **Reusable** — Full 13-entity Chen source, relational designs for 13 relations and 21 FK paths, 3NF/FD proof, data dictionary and Chapter 4. Existing diagrams are programmatically rendered.
- **Evidence owed** — Native draw.io sources opened, reviewed and exported in draw.io. Physical MySQL schema, deterministic sample rows, eight genuine Workbench outputs, selected-index EXPLAIN, final PDFs and clean execution of the consolidated script.
- **Scope** — D0 added planning Markdown and a verbatim copy of the supplied notice. It performed no MySQL work, draw.io edits/exports, implementation, upload, commit or push. D1 is the shortest authorized next step once approved.
- **Checks** — Verified the notice byte-for-byte, all 28 compliance entries, the 10 deadline stages, eight planned screenshot IDs, 332 local links and five original fingerprints. Git whitespace checks passed.

[D0 plan](DEADLINE_SUBMISSION_PLAN.md), [faculty compliance](DEADLINE_REQUIREMENTS_TRACEABILITY.md), [query plan](SQL_ASSESSMENT_QUERY_PLAN.md), [evidence plan](SUBMISSION_EVIDENCE_PLAN.md), [release checklist](SUBMISSION_CHECKLIST.md).

## D1 faculty diagrams

| Check | Verified result |
| --- | --- |
| Chen structure | Four pages, 13 entity types, 78 attributes, 22 relationships and 44 endpoints. Nine strong types, four weak types and four identifying relationships. Verified both reading roles, recursive meter roles, key notation and the logical primary-key crosswalk. [Native source](../database/diagrams/drawio/VoltLedger_Chen_ER.drawio) · [01 ER diagram PDF](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/01_ER_Diagram.pdf) |
| Relational structure | Three pages, 13 relations, 88 columns and 21 FK-to-PK arrows. Verified referencing columns, referenced primary keys, alternate-key groups, composite primary keys, types and nullable paths. [Native source](../database/diagrams/drawio/VoltLedger_Relational_Schema.drawio) · [02 relational schema PDF](../../submission-staging/TXX_Electricity%20Bill%20Management%20System/02_Relational_Schema_Diagram.pdf) |
| Native editor and PDFs | draw.io Desktop 32.8.0 opened both native files through its CLI and exported all seven PDF pages. Its XML export preserved each native object ID, label, parent and connector terminal. All seven PDF pages were visually inspected and their text was checked against the native labels. |
| Preservation and whitespace | The original reference and environment fingerprints, the D0 faculty notice and the original M2/M3 figure hashes match. `git diff --check` passed. |
| Release boundary | The M3 logical diagram is ready for D2 comparison. Staging uses `TXX` until the team number is confirmed. Exact cutoff and official Drive details remain pending for handoff. |

## D2 authentication checkpoint

The initial local socket attempts returned error `1045`. Both schema-scoped non-root login paths subsequently authenticated, and cross-schema access was denied in both directions. [Initial checkpoint](../evidence/database/D2_MYSQL_PREFLIGHT.md) · [Authenticated evidence](../evidence/database/D2_AUTHENTICATED_PREFLIGHT.txt)

## D2 physical schema verification

The 13 relations, 88 columns, 21 FK paths, 30 unconditional candidate keys, eight scoped unique indexes and 21 enforced CHECKs matched across both schemas. The test suite passed eight positive and 50 expected negative cases. Test rollback and a separate development count confirmed zero persisted fixtures. The data dictionary, editable relational diagram and staged PDF now reflect executed MySQL metadata. [Physical verification and per-table results](../database/PHYSICAL_SCHEMA_VERIFICATION.md)

## D4 synthetic sample data verification

The same seed committed in the isolated test and development schemas after a rollback rehearsal. All per-table content fingerprints match. Both schemas passed 759 integrity assertions with zero violations, including independent exact-arithmetic verification of 36 bills and 118 line items. October and November are the billed months and 6 December 2026 is the evaluation date. The reserved CRUD consumer reference is absent. [Seed design and D5 handoff](../database/SAMPLE_DATA_DESIGN.md) · [D4 execution evidence](../evidence/database/D4_SEED_VERIFICATION.md)

## D5 assessed SQL verification

Q01–Q03 each affected one disposable row and returned the fixture to its original logical state. Q04–Q08 returned 36, 20, seven, eight and five rows per run. Independent reconciliation matched the full result values, INR 21,932.42 outstanding and all 13 original relation fingerprints. The canonical bundle and raw CLI grids are ready for the D6 and D7 gates. [SQL portfolio](../database/ASSESSED_SQL_QUERIES.md) · [D5 execution evidence](../evidence/database/D5_QUERY_EXECUTION_RESULTS.md) · [D7 capture manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md)

## D6 index optimization verification

The fixed 20 November collections report used the original 32-payment fixture. Its natural plan changed from `ALL` to `range` on `ix_payments_posted_at`. Actual access rows fell from 32 to two and the result remained two postings totaling INR 931.04. Both schemas retained 532 original rows and matching D2 metadata following test cleanup. The index is experiment-only, with no application migration. [Observed D6 comparison](../evidence/database/D6_OPTIMIZATION_RESULTS.md) · [D7 capture manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md)

## D7 Workbench execution evidence

The eight assessed queries and four O01 steps are staged as native-resolution PNGs with a visual check and SHA-256 for each. The Q01–Q03 transaction rolled back and the O01 trial index was removed. Both schemas retained all 532 records, 13 matching content fingerprints, identical D2 metadata and the verified financial control totals. [Capture results](../evidence/database/D7_SCREENSHOT_CAPTURE_RESULTS.md) · [Screenshot inventory](../evidence/database/D7_SCREENSHOT_INVENTORY.tsv)

## D8 normalization and table descriptions

The report maps 13 Chen entities and 22 relationships, proves 3NF for each implemented relation, and documents 88 physical columns and all key and constraint categories. The B-501 example follows the independent line and payment streams from UNF to 3NF. All 29 PDF pages passed visual and searchable-text checks. Live read-only checks confirmed D2 structure and D4 fingerprints, and the staged diagrams and screenshots matched their preserved hashes. [D8 verification and A1–A8 page crosswalk](../evidence/database/D8_DOCUMENT_VERIFICATION.md)

## D9 consolidated SQL and package audit

The exact staged SQL ran as `voltledger_replay@localhost` in the empty replay schema. It matched the D2 metadata, all 13 D4 fingerprints and all eight D5 grids, and passed 759 integrity assertions with zero violations. O01 reproduced the 32-to-two actual access-row change with equal results, and the script removed both demonstration artifacts. Both original schemas and all prior submission files matched their baselines. [D9 audit and handoff](../evidence/database/D9_FINAL_SUBMISSION_AUDIT.md)
