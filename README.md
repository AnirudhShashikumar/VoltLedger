# VoltLedger

**Electricity Bill Management System**  
Accurate billing. Transparent consumption. Reliable records.

Academic DBMS mini project for **Database Management Systems (1BCS303)**, Third Semester BE Computer Science and Engineering, BMS Institute of Technology and Management, Bengaluru, 2026–27. Faculty topic 21 addresses inaccurate meter readings and bills and inadequate complaint tracking.

## Project status

M0 and M1 were approved. M3 completed the conditional M2 Chen review, logical schema and normalization. The faculty database-design and SQL submission is due Monday, 7 December 2026. D0 planning is complete. The immediate approval gate is D1 native draw.io diagrams. Physical MySQL implementation follows in D2 when authorized. See the [verified status and next gate](docs/planning/PROJECT_STATUS.md).

The planned workflow starts with a consumer and a meter, records cumulative readings, calculates consumption and progressive slab charges, records payments and preserves complaint history. Administrators manage operations and reporting. Consumers view their own meters, bills with itemized slab charges, receipts and complaints. All payments in the project are simulations or academic records.

## Start here

| Need | Document |
| --- | --- |
| Workspace rules and milestone authorization | [Agent instructions](AGENTS.md) |
| M0–M15 scope, checks and evidence | [Master plan](docs/planning/PROJECT_MASTER_PLAN.md) |
| M1 project contract | [Software requirements](docs/planning/SOFTWARE_REQUIREMENTS_SPECIFICATION.md), [business rules](docs/planning/BUSINESS_RULES.md), [role permissions](docs/planning/ROLE_PERMISSION_MATRIX.md), [use cases](docs/planning/USE_CASE_SPECIFICATION.md) |
| M2 conceptual design | [Conceptual model](docs/database/CONCEPTUAL_DATA_MODEL.md), [Chen diagram](docs/database/diagrams/voltledger-chen-complete.svg), [rendering and viva guide](docs/database/ER_DIAGRAM_GUIDE.md) |
| M3 relational design | [Logical schema](docs/database/RELATIONAL_SCHEMA.md), [relational diagram](docs/database/diagrams/voltledger-relational-complete.svg), [normalization](docs/database/NORMALIZATION_ANALYSIS.md), [Chapter 4 draft](docs/academic/CHAPTER_04_DATABASE_DESIGN.md) |
| Faculty intermediate deadline | [Deadline plan](docs/planning/DEADLINE_SUBMISSION_PLAN.md), [faculty compliance](docs/planning/DEADLINE_REQUIREMENTS_TRACEABILITY.md), [staging checklist](docs/planning/SUBMISSION_CHECKLIST.md) |
| Academic requirements and planned evidence | [Requirements traceability](docs/planning/REQUIREMENTS_TRACEABILITY.md) |
| Rubric, acceptance targets and demo order | [Assessment strategy](docs/planning/ASSESSMENT_STRATEGY.md) |
| Repository facts, environment verification and ignore review | [Project status](docs/planning/PROJECT_STATUS.md) |
| Open risks and decision gates | [Risk register](docs/planning/RISK_REGISTER.md), [decision log](docs/planning/DECISION_LOG.md) |
| Report structure and source page guide | [Report blueprint](docs/academic/REPORT_BLUEPRINT.md) |
| Case catalog and execution approach | [Acceptance cases](docs/testing/REQUIREMENTS_ACCEPTANCE_CASES.md), [test strategy](docs/testing/TEST_STRATEGY.md) |
| Stack, trust boundaries and design options | [Architecture overview](docs/architecture/ARCHITECTURE_OVERVIEW.md) |

The original [problem statement](docs/references/problem-statement.png), [project requirements](docs/references/project-requirements.png), [assessment rubric](docs/references/assessment-rubric.png) and [report template](docs/references/dbms-report-format.pdf) are preserved in `docs/references/`. The [Workbench capture](docs/evidence/environment/mysql-workbench-verification.png) supports the local development baseline.

## Planned platform

A responsive Next.js presentation and server application will connect to local MySQL 8.4 LTS with `mysql2`. InnoDB tables, explicit SQL, constraints, transactions and query plans will be central to the demonstration. See the [billing specification](docs/database/BILLING_SPECIFICATION.md) and [data lifecycle policy](docs/database/DATA_LIFECYCLE_POLICY.md) for the M1 domain contract.

Review the workspace using `git status --short --branch` and `git ls-files --others --exclude-standard`. The setup and verification commands for future milestones become runnable when those milestones ship their corresponding scripts.
