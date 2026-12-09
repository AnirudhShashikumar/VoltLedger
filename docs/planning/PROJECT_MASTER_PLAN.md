# VoltLedger master plan

The faculty's seven-entity revision follows the separate [V2 R0–R9 master plan](../../v2/docs/MASTER_PLAN.md). The milestones below preserve the original planning baseline.

Work proceeds from approved domain rules through conceptual and logical design, database implementation, application integration, and academic submission. The critical path is M1–M7, then the smallest end-to-end role workflows in M8–M10, followed by verification and evidence. Faculty scope and safety-sensitive billing and payment invariants take priority when effort needs to be reduced.

Each checkpoint below is a proposed Git message. Commit and push require permission. Verification commands for future milestones describe the scripts or paths to deliver in those milestones. Run all database commands with the dedicated authorized identity and an appropriate target. Keep evidence under `docs/evidence/` with fixture and command context. Verify [project status](PROJECT_STATUS.md) before starting any milestone.

## Intermediate faculty deadline track

The [D0–D9 plan](DEADLINE_SUBMISSION_PLAN.md) sets the immediate order for the **Monday, 7 December 2026** database-design and SQL submission. D0 is complete. **D1 awaits explicit approval** and finishes the native draw.io ER review before D2 physical table creation. D1 also produces the native relational drawing. The [faculty notice](../references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) specifies this intermediate packet. D2 maps to a defined slice of M4, D3 to optional M5 demonstrations, D4 to part of M6, D5–D7 to parts of M12/M13/M14, D8 to report design and D9 to integration and submission checks. See the deadline plan for all gates and durations.

Each original milestone retains its full scope and acceptance criteria. Backend and frontend milestones are deferred until the database packet is ready. Deadline query IDs belong to the [intermediate SQL plan](SQL_ASSESSMENT_QUERY_PLAN.md); the 18-query original portfolio below retains its existing numbering.

## M0 — Workspace and project context initialization

- **Objective and dependency.** Convert the supplied brief and faculty sources into durable workspace instructions. Use the existing repository, references and prior environment evidence.
- **Scope and tasks.** Inspect all five evidence/reference files, inventory the repo, review ignore rules and draft the eleven Markdown documents.
- **Deliverables and academic relevance.** Workspace instructions, roadmap, rubric and requirements matrices, verified status, risk and decision logs, report blueprint, test plan and architecture proposal support all five COs.
- **Risks and acceptance.** Preserve the inputs and distinguish academic obligations, optional material, engineering proposals and decisions. Keep all implementation outside M0. Verify all eleven Markdown files and their local links.
- **Verification and evidence.** Run `git status --short --branch`, `git ls-files --others --exclude-standard`, `git diff --check` and `shasum -a 256 docs/references/* docs/evidence/environment/mysql-workbench-verification.png`. Record the observed results in project status. Check untracked files directly as well.
- **Git and status.** Suggested `docs: initialize VoltLedger project context`. Complete and approved.

## M1 — Requirement analysis and business rules

- **Objective and dependency.** M0 approval authorized M1 to establish the first-release requirements contract.
- **Scope and tasks.** Write actor workflows, functional and quality requirements, permissions and assumptions. Resolve reading slots, missing and backdated readings, correction and replacement, tariff versions and rounding, payment semantics, deletion, complaint transitions and SDG 9 framing.
- **Deliverables and academic relevance.** [SRS](SOFTWARE_REQUIREMENTS_SPECIFICATION.md), [business rules](BUSINESS_RULES.md), workflow, roles and scope documents, billing and lifecycle specifications, [acceptance cases](../testing/REQUIREMENTS_ACCEPTANCE_CASES.md), updated traceability and both report drafts. CO1 and report §§1–2.
- **Risks and acceptance.** Record M0 assumption dispositions and clarify missing inputs, immutable facts, ownership, exact rounding and retry safety. Map cases and avoid unsupported utility policy claims.
- **Verification and evidence.** Check stable IDs and links, independently reconcile integer and fractional reference amounts, review lifecycle and permissions, and run `git diff --check`. Record actual results in [project status](PROJECT_STATUS.md).
- **Git and status.** `docs: define electricity billing requirements`. Complete and approved.

## M2 — Conceptual database design and Chen ER diagram

- **Objective and dependency.** M0 and M1 approval authorized M2 to model the M1 workflows in Chen notation.
- **Scope and tasks.** Identify key attributes, domain events, participation, justified weak entities, relationship bounds and payment/complaint associations. Preserve vector source and exports. System architecture and module diagrams remain separate report work.
- **Deliverables and academic relevance.** [Complete Chen SVG](../database/diagrams/voltledger-chen-complete.svg), report overview, subsystem diagrams, source and PNGs; [conceptual catalogues](../database/CONCEPTUAL_DATA_MODEL.md), [validation](../database/CONCEPTUAL_MODEL_VALIDATION.md) and [Chapter 4 conceptual draft](../academic/CHAPTER_04_CONCEPTUAL_DESIGN.md). CO2 and §§4.1–4.2.
- **Risks and acceptance.** Walk through consumer ownership, replacement, bill inputs, multiple payments and complaint history. Show valid cardinalities and participation on each relation and use standard Chen notation. Review separate reading input roles, check the conditional participation rules and verify the optional exclusive owned complaint link.
- **Verification and evidence.** Run `python3 docs/database/diagrams/render_chen.py` and `git diff --check`; inspect rendered diagrams and complete RV-02 with the scenario walkthrough.
- **Git and status.** `docs: model VoltLedger domain relationships`. Complete. Conditional M2 review was closed in the M3 gate with no diagram correction.

## M3 — Relational schema and normalization

- **Objective and dependency.** The approved M3 brief authorized mapping the M2 model and proving normalization under the M1 rules.
- **Scope and tasks.** Identify candidate keys and functional dependencies, decompose a billing record through 3NF, assess each relation and document referential actions, index candidates and cross-row enforcement.
- **Deliverables and academic relevance.** [Logical schema](../database/RELATIONAL_SCHEMA.md), [complete vector schema](../database/diagrams/voltledger-relational-complete.svg), data dictionary, FD and normalization proofs, integrity, [Chapter 4](../academic/CHAPTER_04_DATABASE_DESIGN.md), and [M4 plan](../database/SCHEMA_IMPLEMENTATION_PLAN.md). CO4 and §§4.3–4.5.
- **Risks and acceptance.** At least six related tables, documented PKs/FKs, 3NF analysis for each approved relation and honest justification for retained historical facts. Explain assignment and tariff preservation, deletion and all gaps in declarative enforcement.
- **Verification and evidence.** Regenerate the SVG with the documented renderer, inspect exports, run logical FD and scenario review, and check repository whitespace. RV-03 is a logical evidence gate.
- **Git and status.** Suggested docs: normalize VoltLedger relational schema. Complete. M4 requires explicit approval.


## M4 — Physical MySQL database implementation

- **Objective and dependency.** After explicit M4 approval, translate the M3 logical design to MySQL DDL using the existing local runtime.
- **Scope and tasks.** Prepare versioned migrations, grants and a data lifecycle for isolated development and testing. Implement PK/FK/UNIQUE/CHECK/defaults and initial workload indexes. Document migration order, repeat behavior, recovery and DDL implicit commits.
- **Deliverables and academic relevance.** Migration SQL, an authorized local migration runner, setup notes and executed constraints/grants evidence. CO4 and §§4.5, 5.1, 5.3.
- **Risks and acceptance.** Review target and account before execution. Successfully create a fresh isolated schema and verify constraints and grants. Record behavior on repeat or interrupted migration.
- **Verification and evidence.** Planned `./scripts/db-migrate.sh` and `./scripts/db-test.sh constraints`. Capture DDL, representative `SHOW CREATE TABLE` output and results in `docs/evidence/sql/constraints.txt`. Review grants in RV-05.
- **Git and status.** `feat: add MySQL schema migrations`. Planned.

## M5 — Billing engine, stored procedures and triggers

- **Objective and dependency.** Translate approved M1 rules into transactional operations over the M4 schema.
- **Scope and tasks.** Implement and evaluate reading, bill, payment and complaint routines, exact slab lines, integrity controls, idempotency, historical ownership, and narrowly scoped audit/history trigger behavior where justified.
- **Deliverables and academic relevance.** Routine and trigger SQL, lock and isolation notes, billing examples, reports on commit/rollback and concurrency. CO3/CO4 and §§5.4, 5.6.
- **Risks and acceptance.** Establish one owner for each invariant. Verify ₹1,825 example, boundary, decimal and zero cases, rollback and independent concurrent callers with no duplicate or overpaid bills.
- **Verification and evidence.** Planned `./scripts/db-test.sh billing` and `./scripts/db-test.sh concurrency`. Capture results in `docs/evidence/sql/billing.txt` and `docs/evidence/testing/sql-results.md`.
- **Git and status.** `feat: implement transactional electricity billing`. Planned.

## M6 — Seed data and database testing

- **Objective and dependency.** Build reproducible cases against the tested schema and routines.
- **Scope and tasks.** Seed synthetic role accounts and meter histories over a fixed historical window. Calculate fixture bills with the same production operation and reconcile against independently derived totals. Add small fixtures for lifecycle and invalid cases.
- **Deliverables and academic relevance.** Deterministic generator or SQL, fixture manifest, tests, and seeded counts and totals. CO3/CO4 and §§5.4, 6.3.
- **Risks and acceptance.** Repeat fixture creation in clean test schemas with reproducible results. Preserve historical tariffs and cover fully paid, partly paid and unpaid states. Capture integrity checks and redacted outputs.
- **Verification and evidence.** Planned `./scripts/db-seed.sh` and `./scripts/db-test.sh all`. Keep `docs/evidence/sql/seed-reconciliation.txt` and `docs/evidence/testing/sql-results.md`.
- **Git and status.** `test: add deterministic billing fixtures`. Planned.

## M7 — Backend architecture and authentication

- **Objective and dependency.** Establish the application server over the verified M6 database and fixture baseline.
- **Scope and tasks.** Initialize Next.js in the approved milestone, select and pin dependencies, add server-only pool, Zod validation, session lifecycle, RBAC and record ownership, and typed error mapping. Integrate minimum read and auth paths. Document the runtime grants.
- **Deliverables and academic relevance.** Application foundation, lockfile, safe configuration example and reproducible auth/service tests. CO5 and §§2.2, 5.2, 5.5, 6.2.
- **Risks and acceptance.** Reject invalid, expired or unauthorized access and cross-consumer reads. Use a non-root role with only intended permissions. Prove errors are safe.
- **Verification and evidence.** Planned `npm ci`, `npm run typecheck`, `npm run test:unit`, and `npm run test:integration`. Keep `docs/evidence/testing/security-results.md` and session/grant review notes.
- **Git and status.** `feat: add server and role-based sessions`. Planned.

## M8 — UI design system and application shell

- **Objective and dependency.** Provide accessible presentation over M7 session and service boundaries.
- **Scope and tasks.** Choose and pin Tailwind/shadcn/ui dependencies at implementation, build desktop/mobile shells, reusable fields and tables, login/profile entry, navigation and feedback patterns. Prepare architecture and module diagrams.
- **Deliverables and academic relevance.** Role-specific shells, reusable components, responsive check results, and architecture/design outlines. CO5 and §§3.2–3.4, 5.2.
- **Risks and acceptance.** Show role-aware navigation and usable mobile and keyboard interactions. Provide clear loading, empty, success and error states. Use database-backed or explicitly empty views through normal entry points.
- **Verification and evidence.** Planned `npm run lint`, `npm run build` and `npm run test:e2e -- --grep 'navigation|accessibility'`. Save reviewed layout captures under `docs/evidence/application/`.
- **Git and status.** `feat: add accessible application shell`. Planned.

## M9 — Administrator portal

- **Objective and dependency.** Deliver the operations workflow over M5 routines, M6 fixtures and M8 shell.
- **Scope and tasks.** Add administrative consumer and meter CRUD, reading entry, tariff/slab control, bill generation, payment recording, complaint management, search and filters, and scoped audit views.
- **Deliverables and academic relevance.** Live admin screens, admin workflow tests, DB state verification and real CRUD captures. CO5 and §§3.3.1, 5.5, 6–7.
- **Risks and acceptance.** Show successful and dependency-protected deletion separately. Verify the full reading→bill→payment chain and approved complaint updates. Make failure and empty states clear.
- **Verification and evidence.** Planned `npm run test:integration` and `npm run test:e2e -- --grep 'administrator'`. Save `admin-create.png`, `admin-read.png`, `admin-update.png`, `admin-delete.png`, `admin-error.png` and `billing.png` in `docs/evidence/application/`.
- **Git and status.** `feat: deliver administrator billing workflow`. Planned.

## M10 — Consumer portal

- **Objective and dependency.** Deliver self-service views and actions on the data generated by M9.
- **Scope and tasks.** Add own profile and meters, consumption, history and bill lines, simulated payments, receipts and complaint submission/history.
- **Deliverables and academic relevance.** Consumer screens, integrated scenarios and ownership checks. CO5 and §§3.3.2, 5.5, 6–7.
- **Risks and acceptance.** Confirm payment retries and accurate balance, preserve complaint transitions and reject unauthorized access to every protected resource.
- **Verification and evidence.** Planned `npm run test:integration` and `npm run test:e2e -- --grep 'consumer'`. Capture `consumer-dashboard.png`, `payments.png` and `complaint-history.png` under `docs/evidence/application/` and record service checks.
- **Git and status.** `feat: deliver consumer self-service portal`. Planned.

## M11 — Reports, analytics and downloadable bills

- **Objective and dependency.** Add decision-oriented reports and bill downloads over verified M9–M10 records.
- **Scope and tasks.** Implement reporting views, dashboard queries, Recharts as appropriate, and scoped downloads with exact bill facts. Reconcile revenue, outstanding balances, consumption and complaint summary across dates.
- **Deliverables and academic relevance.** Views, analytics, downloadable bills, fixture checks, data definitions and screenshots. CO3/CO5 and §§5.4, 6–7.
- **Risks and acceptance.** Avoid fan-out, validate filters and match report metrics to SQL outputs. Verify receipt/export ownership and use textual chart equivalents.
- **Verification and evidence.** Planned `./scripts/db-test.sh reports`, `npm run test:integration` and `npm run test:e2e -- --grep 'reports|downloads'`. Save `docs/evidence/application/reports.png` and reconciliation output.
- **Git and status.** `feat: add billing reports and downloads`. Planned.

## M12 — Academic SQL portfolio and query optimization

- **Objective and dependency.** Demonstrate meaningful executed SQL for approved cases with reproducible plans over M6 and M11.
- **Scope and tasks.** Prepare the portfolio below, select report queries and compare useful `EXPLAIN` plans in an isolated copy. Execute DML against disposable records or fixtures.
- **Deliverables and academic relevance.** Query SQL, descriptions, bind data, outputs, optimizer notes and optional feature demos. CO3 and §§5.4 and 6.3.
- **Risks and acceptance.** Cover report SQL mix and negative cases. Compare equivalent results and record actual access paths, estimated or measured rows, fixture size and tradeoffs. Support timing claims with measurements.
- **Verification and evidence.** Planned `./scripts/db-portfolio.sh`; save `docs/evidence/sql/query-outputs.md`, Workbench screenshots and `docs/evidence/sql/explain-before-after.txt`.
- **Git and status.** `docs: demonstrate SQL queries and optimizer plans`. Planned.

## M13 — Comprehensive quality assurance

- **Objective and dependency.** Verify the M4–M12 system end to end before writing final conclusions.
- **Scope and tasks.** Run the agreed database, unit, integration and browser cases in isolated fixtures. Review security, responsiveness, failures and regression fixes. Associate evidence with the tested source revision or working snapshot.
- **Deliverables and academic relevance.** Test manifest, actual results, reproducible run instructions and validated evidence for Chapters 6–7 and all COs.
- **Risks and acceptance.** All mandatory cases executed with recorded results, critical correctness and authorization cases passing, and known limitations dispositioned. Reproduce from a clean setup with documented prerequisites.
- **Verification and evidence.** Planned `./scripts/db-test.sh all`, `npm run lint`, `npm run typecheck`, `npm run test:unit`, `npm run test:integration`, `npm run test:e2e` and `npm run build`. Collect `docs/evidence/testing/verification.md`.
- **Git and status.** `test: verify VoltLedger workflows end to end`. Planned.

## M14 — Academic report, diagrams and evidence compilation

- **Objective and dependency.** Compose the submission-ready report from actual M13 findings and faculty-confirmed front matter.
- **Scope and tasks.** Write Chapters 1–8, references and department appendix. Assemble authentic diagrams and screenshots, confirm report layout and cross-references, and resolve institutional report details.
- **Deliverables and academic relevance.** Editable report and rendered `docs/academic/voltledger-report.pdf` or authorized private submission copy where needed. RV-01 and all COs.
- **Risks and acceptance.** Verify page count, front matter, IEEE references, figure/table captions, conclusion claims, diagram legibility and accurate evidence. Keep personal submission records private.
- **Verification and evidence.** Use `pdfinfo docs/academic/voltledger-report.pdf` and `pdftoppm -png docs/academic/voltledger-report.pdf` with a temporary output prefix. Save a rendered-page checklist and source/evidence mapping.
- **Git and status.** `docs: prepare the VoltLedger academic report`. Planned.

## M15 — Demonstration, viva preparation and final submission

- **Objective and dependency.** Rehearse and package the verified M14 submission.
- **Scope and tasks.** Run the assessment strategy demo, prepare viva prompts around ER, FDs, constraints, decimal billing, locks, plans and authorization, and assemble the faculty-approved package.
- **Deliverables and academic relevance.** Demonstration script, viva notes, rehearsal log and submission checklist for all COs. Any external submission remains subject to explicit authorization.
- **Risks and acceptance.** Reproduce the demo from a clean deterministic fixture and explain every major design choice. Verify the required package opens and corresponds to the reviewed version.
- **Verification and evidence.** Planned `./scripts/db-test.sh all`, `npm run build`, `npm run test:e2e`, and `git status --short --branch`. Record rehearsal steps and package manifest.
- **Git and status.** `docs: prepare VoltLedger demo and viva`. Planned.

## Seed planning

Targets are approximately 2 admins, 50 consumers, 60 meters, 12 billed periods, 780 readings (60 baselines plus 720 period endpoints), 720 bills, at least 500 payments, 30 complaints and 2 historical tariff versions. These counts assume 60 full histories with a common 12-period window. Use consistent tariff dates and non-decreasing readings; generate payments within outstanding amounts, include paid/partial/unpaid cases, and generate complaint history that matches the final status. Keep incomplete cycles and exceptional lifecycle fixtures separate from the main counts.

## SQL portfolio

All 18 items are planned. Tie each to a requirement and actual persisted data. Display SQL text or calls, fixture inputs and executed output.

| ID | Project task and SQL concept |
| --- | --- |
| Q01 | Create an eligible synthetic consumer or meter, INSERT. |
| Q02 | Locate the new record and a missing identifier, SELECT and empty results. |
| Q03 | Change an allowed contact or meter field, UPDATE with an explicit key. |
| Q04 | Delete the unreferenced demonstration record and show a referenced rejection, DELETE and referential integrity. |
| Q05 | List bills with billed consumer and meter information, INNER and multi-table JOIN. |
| Q06 | Find consumers with no bill in a period, LEFT JOIN and NULL handling. |
| Q07 | Explain an itemized bill from reading inputs, tariff version and charge lines, multi-table JOIN. |
| Q08 | Reconcile one bill’s outstanding by aggregating payment rows before joining, aggregate and reporting view. |
| Q09 | List bills above a selected period’s mean bill total, scalar nested query. |
| Q10 | Retrieve open complaints with recent events, JOIN and ordering. |
| Q11 | Find bills with no posted payments, correlated NOT EXISTS. |
| Q12 | Find meters above a consumption threshold by month, SUM, GROUP BY and HAVING. |
| Q13 | Summarize monthly posted revenue by receipt date, grouped report/view. |
| Q14 | Reconcile complaint statistics across status and period, aggregate/view. |
| Q15 | Compare indexed consumer-period bill access before and after an index change, EXPLAIN and index choice. |
| Q16 | Create a reading/bill through the approved stored routine and inspect results, stored procedures and constraints. |
| Q17 | Demonstrate successful COMMIT and forced ROLLBACK and inspect audit or complaint-history output, trigger where implemented and ACID. |
| Q18 | Use two independent sessions on one outstanding balance and compare results, isolation, locking and concurrency. |
