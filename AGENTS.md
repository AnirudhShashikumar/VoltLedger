# VoltLedger workspace instructions

VoltLedger is the product name for **Electricity Bill Management System**, topic 21 for Database Management Systems (1BCS303), Third Semester BE Computer Science and Engineering, BMS Institute of Technology and Management, Bengaluru, academic year 2026–27. Product tagline is “Accurate billing. Transparent consumption. Reliable records.”

## Start of every session

1. Read this file, [project status](docs/planning/PROJECT_STATUS.md), [master plan](docs/planning/PROJECT_MASTER_PLAN.md), and the relevant traceability and decision entries. Inspect the repository with `git status --short --branch` and preserve existing changes.
2. Check which milestone the user explicitly approved. Work within its scope. Record unknowns in the risk or decision log with the milestone that must resolve them.
3. Treat the [faculty problem statement](docs/references/problem-statement.png), [project requirements](docs/references/project-requirements.png), [rubric](docs/references/assessment-rubric.png), and [report template](docs/references/dbms-report-format.pdf) as academic authorities. Read the assignment for scope and the rubric for assessment. Use the template for report instructions and scoring descriptors. Record discrepancies with source locations and seek faculty confirmation when the supplied references cannot resolve them. Use the user-approved brief and decision log for engineering choices. Environment evidence describes the environment at capture time.
4. Preserve original sources and evidence. Give dated, reproducible descriptions of what was inspected, tested, or observed. Use proposed or pending language for everything awaiting implementation, verification, or approval.

## Academic priorities

- Deliver a clear problem statement and functional and non-functional requirements. Connect readings, progressive slab billing, payments, and complaints in one demonstrable database workflow.
- Produce a standard Chen ER diagram with cardinalities and participation, and a separate relational schema diagram. Design at least six related tables. Explain candidate keys, functional dependencies, 1NF through 3NF, and the mathematical and historical meaning of persisted facts.
- Demonstrate live application Create, Read, Update, and Delete with a safely deletable record and a separate dependency-protected case. Plan clear validation and safe database-error handling.
- Prioritize meaningful, executed SQL with output and edge cases. Preserve an explanation of observed `EXPLAIN` plans and index tradeoffs. The [report blueprint](docs/academic/REPORT_BLUEPRINT.md) governs report structure and publication checks.

## Architecture and coding

- Use the approved milestone to verify and pin dependency versions. The planned stack is Next.js App Router, React, strict TypeScript, Tailwind CSS, shadcn/ui, Recharts, Zod, and `mysql2` with MySQL 8.4 LTS and InnoDB. Keep the browser, server application, and database responsibilities explicit. Keep readable parameterized SQL visible in version control and out of the browser bundle.
- Keep modules small and name domain concepts consistently. Validate request shape at server boundaries and protect invariants at the database layer. Use centralized safe error mapping. Reuse existing transaction and authorization paths.
- Prefer clear, accessible UI with consistent components, keyboard access, real database-backed data, and loading, empty, success and failure states. Keep the course project explainable in viva.
- Keep AI, blockchain, IoT, microservices, real gateways and other unrelated additions outside the project scope. Local development uses the existing Homebrew MySQL installation.

## Database and security

- Use versioned SQL migrations and deterministic synthetic fixtures. Publish reversible procedures where appropriate and document MySQL DDL implicit-commit implications. Maintain PKs, FKs, uniqueness, domain constraints and deliberate delete policies. Design and test cross-row rules under concurrency.
- Keep authoritative monetary calculations in exact decimal arithmetic using MySQL `DECIMAL`. Approve scales and rounding in M1 and test the full workflow. Pin bills to historical inputs and tariff versions. Keep billed facts and payment evidence traceable.
- Use non-root identities for migrations, application operations and testing, with distinct least-privilege grants and isolated test data. Use parameter binding for values and allowlists for dynamic SQL structure. Keep secrets in environment variables or approved secret storage. Never retrieve, request, print, or store the MySQL root password.
- Hash passwords with an established password-hashing implementation. Use secure cookie-based sessions with expiry and revocation. Enforce both role checks and ownership in server paths, including downloads and receipts. Protect state changes from cross-site submission. Keep secrets, personal data, stack traces and raw database errors out of UI messages, logs, fixtures and published evidence.
- Make transaction ownership, lock order, rollback and retry behavior explicit. Assign each business invariant one authoritative implementation. Use triggers only where their behavior stays clear and demonstrable.

## Testing and evidence

- Execute SQL integration and integrity tests using isolated local MySQL data. Use unit and service integration tests where appropriate and Playwright for critical UI paths. Preserve fixture seed, tool versions, commands, actual outcomes and failure diagnostics. Run positive, boundary, empty, duplicate, invalid, role and ownership cases.
- Store reviewed evidence under `docs/evidence/environment/`, `sql/`, `application/`, or `testing/` as appropriate. Use descriptive filenames, link evidence from test and requirement IDs, and check screenshots for readable output and sensitive information. Review examples and estimates as such.
- Keep the [requirements matrix](docs/planning/REQUIREMENTS_TRACEABILITY.md), [assessment strategy](docs/planning/ASSESSMENT_STRATEGY.md), [status](docs/planning/PROJECT_STATUS.md), [risk register](docs/planning/RISK_REGISTER.md), and [decision log](docs/planning/DECISION_LOG.md) current. A proposal becomes verified only when its linked evidence supports the claim.

## Milestone and Git protocol

- Start each approved milestone with its scope, dependencies and exit checks. Verify the relevant implementation paths, capture evidence and update the planning records before presenting the checkpoint. Stop for explicit approval before the next milestone. Approval to begin a milestone does not grant permission to commit or push.
- Use `main` as the baseline and the `codex/` prefix if a task branch is authorized without another naming convention. Prefer focused checkpoints and concise imperative messages. Inspect staged or untracked paths for secrets and unintended changes. Preserve others’ changes and avoid rewriting history.
- A milestone is done when its deliverables are usable, acceptance checks have evidence, source references are preserved, and outstanding decisions are assigned to the right gate. Application completion also requires real DB-backed workflows, measured correctness, report-ready screenshots and a reproducible demo.
- M0 authorizes planning Markdown and read-only checks only. Application scaffolding, dependency installation, MySQL provisioning or configuration, migrations, schemas, stored routines, seed data and fabricated evidence are outside this milestone.
