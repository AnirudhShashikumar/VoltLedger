# Requirements and assessment traceability

Source keys are [PS](../references/problem-statement.png) for faculty topic 21, [PR](../references/project-requirements.png) for project requirements, [AR](../references/assessment-rubric.png) for rubric and [RF](../references/dbms-report-format.pdf) for report template. RF citations use physical PDF page numbers. The project brief adds engineering requirements. Test IDs are defined in the [test strategy](../testing/TEST_STRATEGY.md), demo IDs in the [assessment strategy](ASSESSMENT_STRATEGY.md), and query IDs in the [master plan](PROJECT_MASTER_PLAN.md#sql-portfolio).

Faculty obligations below were inspected in M0. Implementation/evidence status for every row is **planned**. File paths are intended deliverables. Update status with the exact execution record or review when the milestone closes.

## Mandatory academic and domain requirements

| ID | Source and requirement | Planned implementation and gate | Acceptance |
| --- | --- | --- | --- |
| AC-01 | PS, PR, AR CO1. Document the inaccurate-reading/billing and complaint problem, functional and non-functional requirements. | Approved requirements, scope and rules in M1. | Each meaningful workflow and quality requirement has acceptance examples and traceability. |
| AC-02 | PS. Use readings to calculate electricity bills with slab tariffs and track payments and complaints. Represent Consumer, Meter, Reading, Tariff, Bill and Complaint. | Concept model M2, routines M5, connected admin/consumer flows M9–M10. | A demo shows reading, bill, payment and complaint from persisted data. |
| AC-03 | PR, RF p. 18, AR CO2. ER diagram includes entities, attributes, relationships, cardinality and correct notation. | Standard Chen diagram, keys and participation in M2. | RV-02 reviews every approved workflow against a readable Chen diagram. |
| AC-04 | PR, RF pp. 19–20, AR CO4. Map at least six related tables with PK/FK to a documented relational schema. | Separate FK→PK diagram, table definitions and field dictionary in M3, physical DDL M4. | RV-03 and DB19 show valid linkage, correct key definitions and protected dependent records. |
| AC-05 | PR, RF pp. 19–20, AR CO4. Normalize all tables through 3NF and explain removal of redundancy. | Candidate keys, FDs, worked decomposition, anomaly discussion and relation-level check in M3. | Explain 1NF, 2NF and 3NF, and any intentionally preserved historical fact. |
| AC-06 | PR, RF p. 22, AR CO3. SQL insertion, retrieval, update, deletion and reporting with joins, subqueries, aggregate functions and edge cases. | M12 query portfolio with report-ready set, checked outputs and meaningful purposes. | Eight distinct report queries cover INSERT/UPDATE/DELETE, two JOINs, two nested queries and GROUP BY/HAVING. Demonstrate empty, duplicate and invalid results. |
| AC-07 | RF p. 22, AR CO3. Query optimization. | Inspect plans and a candidate index on equivalent test data in M12. | RV-04 records queries, outputs, fixture, observed plans and an evidence-based interpretation. |
| AC-08 | PR, RF p. 23, AR CO5. Simple DB-connected UI with working Create, Read, Update and Delete and proper error handling. | M7–M10 server connectivity, record management and proven DB state. | Complete D05 with a real delete, persisted UI results and a safe negative case. |
| AC-09 | PR, RF pp. 1–34, AR CO1. Report in prescribed format. | M14 report with front matter, eight chapters, references and departmental appendix. | RV-01 verifies format, 25–35 pages excluding front matter, evidence and all report content. |
| AC-10 | RF pp. 13, 16–17. SDG 9 and system analysis/design. | M1 scope/SDG rationale, M2/M8 diagrams, M14 report. | Include 2–3 project-specific SDG 9 sentences, three-tier architecture, module descriptions and a Level-0 DFD. |
| AC-11 | RF pp. 25–28, AR CO3/CO5. Testing and screenshots. | Unit, integration/system and query edge cases plus full-width actual results. | Include run-backed test statuses, four CRUD screenshots, at least one error screenshot and relevant Workbench outputs. |
| AC-12 | AR, RF pp. 1, 4–5. Address all five COs and include the evaluation and allotment sheets. | Evidence mapping and faculty-use front matter in M14–M15. | Every criterion can be found and demonstrated. Faculty assigns ratings. |

## Faculty recommendations and template examples

| ID | Guidance | Planned treatment |
| --- | --- | --- |
| REC-01 | PR, RF pp. 23–24. Triggers, stored procedures and COMMIT/ROLLBACK add value and are optional for faculty. | Plan procedures and transactions under the brief. Evaluate a narrow trigger. Include §5.6 only for capabilities actually implemented. |
| REC-02 | RF pp. 14–15. Example functional sections, security/usability expectations and a 2–3 second performance example. | Adapt the functional list and stack to actual scope, and turn any timing target into a measurable requirement before claiming it. |
| REC-03 | RF pp. 16–17, 27–28. Module diagrams and typical UI and SQL screenshots. | Plan admin and user diagrams and actual important screens. Treat self-registration and the sample technologies as examples subject to approved scope. |
| REC-04 | RF pp. 21, 30. Main DDL in Chapter 5, full scripts may be in an appendix, and references should use books, papers and official documentation. | Keep full versioned scripts in the repo and confirm any appendix placement. Use IEEE style and documentation matching implementation. |

## Project engineering requirements and enhancements

| ID | Planned requirement or enhancement | Gate and proof |
| --- | --- | --- |
| ENG-01 | Validate cumulative readings, prevent duplicate slots, handle missing, correction, replacement and historical readings. | M1/M5, A-01/A-04, DB05–DB09. |
| ENG-02 | Use contiguous progressive slabs, exact decimals, defined rounding, valid tariff dates, one bill per period and preserved history. | M1/M5, A-02/A-03, DB01–DB04, DB10–DB14. |
| ENG-03 | Track partial and full payment, prevent overpayment and duplicates, and reconcile receipts and balances. | M1/M5/M10, A-06, DB15–DB18, IT03. |
| ENG-04 | Track complaints and status history with allowed transitions, visible resolution and protection of staff notes. | M1/M5/M10, A-05, DB20, IT11, UI04. |
| ENG-05 | Use explicit parameterized SQL, local MySQL with separate non-root identities, session auth, server RBAC and ownership, validation and safe error handling. | M4/M7–M13, A-08/A-09, RV-05, IT01 and IT05–IT10. |
| ENG-06 | Use MySQL transactions and stable lock ordering for billing, payments and complaint changes. Evaluate routines and audit/history triggers without repeated logic. | M5–M6, DB14, DB16–DB18, DB20 and D07. |
| ENG-07 | Produce reporting views for bills, outstanding, revenue, consumption and complaints. Show responsive dashboards, searchable/filterable tables and scoped bill downloads and receipts. | M8–M11, A-10, IT04, UI01, UI05–UI06. |
| ENG-08 | Reproducible synthetic dataset, SQL plans and application/evidence runs with no real consumer data. | M6/M12–M15, seed reconciliation, RV-04–RV-05 and verification manifest. |

Open assumptions are A-01–A-10 in the [decision log](DECISION_LOG.md#confirmation-queue). These include billing and tariff cutoffs, decimal rules, lifecycle and deletion, payment semantics, complaint states, submission and reporting. Confirm them at the specified gate.

## Criterion-to-evidence matrix

Report sections below use final report numbering. Each row maps the named rubric criterion to its planned proof, including how the proof will be accepted.

| Criterion | Requirements | Planned implementation and database concept | Test or review | Demo | Planned evidence file | Report | Acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CO1 Problem statement clarity | AC-01, AC-02 | Domain problem and actor workflow, operational data requirements | RV-01 | D01 | `docs/planning/REQUIREMENTS.md` | §1.3 | Topic 21 and expected reading-to-bill, payment and complaint flow are explicit. |
| CO1 Functional and non-functional requirements | AC-01, AC-10, ENG-01–ENG-08 | Requirement IDs and acceptance rules; consistency, query behavior and access scope | RV-01, DB01, IT03 | D01, D06 | `docs/planning/REQUIREMENTS.md`, `docs/planning/BUSINESS_RULES.md` | §§1.4–1.6, 2.1–2.3 | Functional and quality requirements are measurable and linked to cases. |
| CO1 Report quality and format | AC-09, AC-11, AC-12 | Report and evidence catalog by CO, chapter and case ID | RV-01 | D01 | `docs/academic/voltledger-report.pdf` or approved private copy | Front matter and Chapters 1–8 | Template, output proof, references and appendix checked. |
| CO2 Entities and attributes | AC-02, AC-03 | Model core entities and necessary roles and lifecycle data; keys and attributes | RV-02 | D02 | `docs/database/chen-er.pdf` | §§4.1–4.2 | All entity identities and required attributes are shown. |
| CO2 Relationships and cardinality | AC-03 | Model participation and cardinalities including optional payments and multiple history entries | RV-02 | D02 | `docs/database/chen-er.pdf` | §4.1 | Every relationship marks cardinality and participation. |
| CO2 Completeness | AC-02, AC-03 | Walk approved paths and exceptions through conceptual model | RV-02, DB09 | D02 | `docs/database/chen-er.pdf` | §§4.1–4.2 | Coverage of account/meter-to-bill and complaint lifecycle shown on valid scenarios. |
| CO2 Notation correctness | AC-03 | Chen shapes and symbols, with weak entities only where supported | RV-02 | D02 | `docs/database/chen-er.pdf` | §4.1 | Shapes, key notation, relationships and participation meet Chen convention. |
| CO3 Query correctness | AC-06, ENG-02, ENG-07 | Explicit SQL DML and aggregations, compare with manual values and persisted effects | RV-04, DB01, IT04 | D04, D06 | `docs/evidence/sql/query-outputs.md` | §§5.4.1, 5.4.4 | Outputs and row changes match expected fixtures. |
| CO3 Use of joins and subqueries | AC-06 | INNER/LEFT and multi-table joins; scalar and correlated nested queries | RV-04, IT04 | D04 | `docs/evidence/sql/query-outputs.md` | §§5.4.2–5.4.3 | Two useful JOINs and two useful nested queries have executed output. |
| CO3 Query optimisation | AC-07 | Filter/index choices and observed access paths | RV-04 | D04 | `docs/evidence/sql/explain-before-after.txt` | §5.4.5 | Compare plans with equivalent declared predicates, output and fixture. |
| CO3 Handling edge cases | AC-06, AC-11, ENG-01–ENG-03 | Unique, domain/FK checks, safe no-result output, rollback | DB05–DB07, DB13, DB16–DB19, UI02 | D04, D07 | `docs/evidence/testing/sql-results.md` | §6.3 | Empty, duplicate, invalid, missing and referential cases match actual results. |
| CO4 1NF / 2NF / 3NF applied | AC-05 | Worked progressive decomposition and schema-wide check; keys and FDs | RV-03 | D03 | `docs/database/NORMALIZATION.md` | §4.4 | Actual dependencies explain each normal form and the decomposed tables. |
| CO4 Elimination of redundancy | AC-05, ENG-02–ENG-03 | Store immutable bill facts and derive current balance; avoid repeated descriptors | RV-03, DB12, IT04 | D03, D06 | `docs/database/NORMALIZATION.md` | §4.4 | Demonstrate removed duplication and justify any historical facts retained. |
| CO4 Key constraints (PK/FK) | AC-04 | InnoDB enforced keys, uniqueness and target deletion policies | RV-03, DB06, DB19 | D03, D05 | `docs/evidence/sql/constraints.txt` | §§4.3, 4.5, 5.3 | Enforced constraints match the model and invalid references fail. |
| CO4 Schema documentation | AC-04, AC-05 | Mapped relation diagram and data dictionary with column/type/key definitions | RV-03 | D03 | `docs/database/relational-schema.pdf`, `docs/database/DATA_DICTIONARY.md` | §§4.2–4.5 | Reviewer can trace table definitions and FK arrows to migrations. |
| CO5 DB–UI connectivity | AC-08, ENG-05 | Role workflows with pool and server-only access; persist and reload data | IT02–IT03, UI02 | D05, D06 | `docs/evidence/application/billing.png`, `docs/evidence/testing/verification.md` | §§5.2, 5.5 | Application results reflect real SQL-backed records and accurate bill lines. |
| CO5 CRUD operations | AC-08, AC-11 | Real, authorized CRUD with dependency-safe DELETE | IT07, UI02–UI03 | D05 | `docs/evidence/application/admin-{create,read,update,delete}.png` | §§5.5, 7 | Four separate results with persisted row evidence, including actual DELETE. |
| CO5 User interface design | AC-08, ENG-07 | Responsive roles, labelled forms, search, chart and table usability | UI01, UI02, UI06 | D05, D06 | `docs/evidence/application/consumer-dashboard.png`, `docs/evidence/application/reports.png` | §§3.3, 7 | Clear mobile and desktop flows, status and empty results. |
| CO5 Error handling | AC-08, AC-11, ENG-05 | Translate validation and DB failures to safe responses, preserve transaction state and scope | UT04, IT05–IT10, UI07 | D05, D07 | `docs/evidence/application/admin-error.png`, `docs/evidence/testing/security-results.md` | §§5.5, 6.2, 7 | At least one useful captured error with matching state check and no sensitive leak. |
