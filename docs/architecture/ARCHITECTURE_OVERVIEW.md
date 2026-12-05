# Architecture overview

**Design state:** M1 business rules, the M2 conceptual model and the M3 logical schema are established. Physical DDL, runtime enforcement and dependency versions remain subject to later approvals.

## System boundaries

| Tier | Planned components | Responsibilities |
| --- | --- | --- |
| Presentation | Next.js App Router, React, strict TypeScript, Tailwind CSS, shadcn/ui, Recharts | Role-specific pages, accessible forms, table filters and pagination, progress and feedback, bill lines and charts derived from API results. Use navy and electric blue accents, neutral surfaces and Inter or Geist. Use a responsive sidebar, visible focus, labelled controls and textual alternatives for charts. |
| Application | Node.js Next.js server components and route handlers, services, Zod, session and authorization helpers | Validate input, authenticate sessions, enforce roles and record ownership, coordinate calls, bind SQL parameters, map domain errors and build responses. Share server services across entry points. Use centralized error mapping and server-only config. |
| Data | Local MySQL 8.4 LTS, InnoDB, `mysql2` pool, versioned SQL | Persist relational facts, enforce constraints, calculate authoritative bills, record transaction outcomes and provide traceable reports. Keep migrations, routines, views, fixtures and test SQL readable. |

Browser → Next.js server → pooled MySQL connection → InnoDB. Each request checks identity and authorization on the server. A multi-statement transaction stays on one checked-out connection and releases it on success or failure. Server-side pages and API endpoints call the same protected services. Set the business date convention separately from storage and audit timestamp conventions.

## Function and permissions

| Module | Administrator | Consumer |
| --- | --- | --- |
| Consumers and meters | Create, inspect and update records, safely delete an unreferenced demo record, and retire records with history. Provision consumer account invitations. | View assigned meters and manage permitted own profile fields. |
| Readings and tariffs | Record cumulative readings and manage proposed tariff versions and slabs. Publish only valid slab sets. | View own consumption history. |
| Billing | Generate and review bills, inspect input readings and tariff, and view outstanding balances. | View and download own current and historical bills with itemized progressive slab charges. |
| Payments | Record full or partial payment and reconcile outstanding amounts. | Simulate payment against an own bill and view own receipts and payment history. |
| Complaints | Review, filter and change allowed statuses with resolution notes. | Submit complaints and see own status and history. |
| Reporting and audit | View consumption, revenue, outstanding and complaint results, and selected operational audit events. | View own dashboard with database-backed balances and consumption. |

Baseline demo scope is the dependency-safe CRUD flow, reading-to-bill calculation, payment accounting, complaint lifecycle, secure role checks and an SQL-backed report. Downloads, charts and expanded audit interface follow the core flows. See the [role matrix](../planning/ROLE_PERMISSION_MATRIX.md) for enrollment, historical meter reads and complaint transitions.

## Billing and history

- The [billing specification](../database/BILLING_SPECIFICATION.md) defines authoritative month-end endpoints, the opening baseline, exact decimal scales, per-line half-up paise rounding and immutable bill facts. Select the tariff by the billed month. Keep the amount and input lineage in one transaction.
- The [data lifecycle policy](../database/DATA_LIFECYCLE_POLICY.md) defines boundary-only meter changes, single lifetime meter owner, audited late entry/correction and the dependency conditions for deletion. Serialize changes affecting the same reading or period consistently according to the later transaction design.
- Keep a uniqueness backstop for issued meter-month. Serialize payment postings and request identity checks, then use the fresh authoritative balance. Review the chosen isolation level, visibility after waiting and safe retries in M5. See [payment and tariff rules](../planning/BUSINESS_RULES.md).
- Validate each complaint transition against its expected current state. Append the event with actor, instant and allowed note in the same atomic operation. Use the [complaint lifecycle](../planning/BUSINESS_RULES.md#complaint-lifecycle) for permitted actors and edges.

## Conceptual and logical data model

The [M2 conceptual model](../database/CONCEPTUAL_DATA_MODEL.md) contains 13 entity types and 22 named relationships. It separates opening and closing input roles, preserves exact published tariff and bill line provenance and treats a receipt as an immutable payment reference and projection. A consumer may exist before enrollment and retaining an actor account supports access revocation without erasing history. The [conceptual constraint catalogue](../database/CONCEPTUAL_CONSTRAINTS.md) identifies conditions outside local relationship cardinalities.

The [M3 schema](../database/RELATIONAL_SCHEMA.md) selects 13 relations, preserves contextual keys and separates structural FK paths from cross-record rules. See the [M4 plan](../database/SCHEMA_IMPLEMENTATION_PLAN.md) for creation order, privileges and verification. Session storage and technical diagnostics remain downstream choices.

## Routines, integrity and reporting

| Candidate | Planned evaluation |
| --- | --- |
| `sp_record_meter_reading` | Lock the meter, check eligibility and chronological neighbours as needed, enforce a unique reading slot and return safe domain outcomes. |
| `sp_generate_bill` | Keep one authoritative slab calculation. Verify input lineage and tariff, write header and lines atomically and protect the period key. |
| `sp_record_payment` | Lock consistently on the bill, check idempotency and current outstanding, append an exact amount and reject overpayment. |
| `sp_update_complaint_status` | Validate the transition and write history once. Compare a procedure-owned history insert against a trigger without shared ownership. |
| Triggers | Evaluate a narrow audit or complaint history trigger and demonstrate its rollback behavior. Prefer declarative constraints for row-local checks. Avoid duplicating validation and ensure actor attribution uses a trustworthy application context. |
| Views | Plan consumer bill summary, outstanding balances, revenue summaries, consumption summaries and complaint statistics. Define the aggregation grain first. Aggregate payments before joining bill lines to prevent multiplied totals. Group revenue by payment date and consumption by approved billing period. |

M5 must document one caller or routine as transaction owner for each mutation, rollback on errors and a bounded retry policy when idempotency permits. In M12, evaluate indexes for selective access patterns such as meter/date, consumer/period, bill/payment lookup and status/date. Retain an index only with a documented integrity or query benefit. Preserve the observed optimizer choice and dataset size.

## Security and operational checks

Use separate local migration, runtime and test identities. Runtime grants are limited to necessary reads and permitted writes or routine EXECUTE. Review definer/invoker context for views and routines. Test identities target isolated schemas. Use server-side password hashing, opaque sessions where feasible, cookie scope and expiry, logout invalidation, CSRF protection and rate limiting appropriate to the approved local demo. Validate all objects by ownership as well as role. Parameterize values and allowlist sort keys and similar SQL structure. Keep errors actionable without leaking query text, secrets, connection details or unrelated records. Review exports and logs for the same authorization guarantees. Deliver version-specific grant reviews at M4/M7.
