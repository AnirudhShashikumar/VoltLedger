# Architecture overview

**Design state:** M0 proposal. M1 approves business rules, M2 the conceptual model, M3 the logical model and constraints, and later milestones the physical implementation and dependency versions.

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
| Consumers and meters | Create, inspect and update records, safely delete an unreferenced demo record, and retire records with history. Provision accounts subject to the M1 decision. | View assigned meters and manage permitted own profile fields. |
| Readings and tariffs | Record cumulative readings and manage proposed tariff versions and slabs. Publish only valid slab sets. | View own consumption history. |
| Billing | Generate and review bills, inspect input readings and tariff, and view outstanding balances. | View and download own current and historical bills with itemized progressive slab charges. |
| Payments | Record full or partial payment and reconcile outstanding amounts. | Simulate payment against an own bill and view own receipts and payment history. |
| Complaints | Review, filter and change allowed statuses with resolution notes. | Submit complaints and see own status and history. |
| Reporting and audit | View consumption, revenue, outstanding and complaint results, and selected operational audit events. | View own dashboard with database-backed balances and consumption. |

Baseline demo scope is the dependency-safe CRUD flow, reading-to-bill calculation, payment accounting, complaint lifecycle, secure role checks and an SQL-backed report. Downloads, charts and expanded audit interface follow the core flows. Account provisioning, consumer access to retired or transferred meters and exact complaint transitions require M1 review.

## Billing and history

- A bill is based on two eligible cumulative readings for the same meter. Compute current minus previous, allowing equal readings for zero consumption. Candidate uniqueness is meter plus reading slot and meter plus canonical billing period. Confirm slot, alignment and close rules in M1. If arbitrary intervals are approved, duplicate prevention also needs an overlap check and serialization. Test same-meter and endpoint linkage as cross-table invariants.
- Candidate reading policy is to reject estimated or cross-meter deltas, defer billing for missing endpoints, and permit controlled backfill only if chronology and already-issued bills stay intact. A replacement needs a close-out and new baseline. M1 must decide split periods, gaps, rollover, transfers and how to handle a correction after issuance. Preserve the billed account even if live assignment changes.
- Treat tariff effective periods as non-overlapping half-open ranges within an approved category. Require contiguous slabs from zero with exactly one open-ended final band. A publication transaction prevents simultaneous overlap checks from admitting invalid versions. Candidate rate selection is a single approved version at an agreed billing boundary. M1 must specify boundary, timezone and mid-period change policy. Retain immutable published versions and preserve the applied tariff and bill lines.
- Use exact MySQL decimal arithmetic. Proposed illustrative tariff charges ₹3.00, ₹4.50 and ₹6.00 per kWh for successive 100 kWh blocks, then ₹7.50 per kWh, plus a ₹100 fixed charge. At 1250→1600 kWh, the 350 kWh energy charge is ₹300 + ₹450 + ₹600 + ₹375 = ₹1,725 and the bill is ₹1,825. These are academic illustration rates. Candidate rounding is to the nearest paise per charge line, with halves rounded up for non-negative charges, then sum posted lines. Approve scales, limit checks, rounding and fixed-charge treatment before implementation. Carry database decimal values as exact representations through the application.
- Serialize bill generation on a stable parent lock, confirm the eligible readings and tariff, calculate bill and charge lines, and commit them together. Keep a database uniqueness backstop for duplicate bills. Calculate outstanding from the billed total and posted payments. Serialize payment inserts on the bill row before reading the authoritative balance. Review consistent-read behavior under the chosen isolation level so a waiting operation sees committed payments. Confirm retry and request idempotency behavior in M1, including conflicts when an existing key is reused with different input.
- Append each approved complaint transition with prior and new status, actor, time and permitted note as one atomic update. Keep customer-visible notes and administrative audit fields appropriately scoped.

## Data model questions for M2 and M3

The twelve candidates from the brief are `users`, `consumers`, `meters`, `meter_readings`, `tariffs`, `tariff_slabs`, `bills`, `bill_items`, `payments`, `complaints`, `complaint_history`, and `audit_logs`. Derive the actual table set from approved requirements. Evaluate account-to-consumer participation, whether server-side sessions need a separate relation, whether meter ownership needs dated assignments, and where payment idempotency and historical consumer identity belong. Identify natural candidate keys in addition to surrogate IDs. Compare immutable historical facts and derived balances to duplicated source attributes. Show dependency preservation and lossless decompositions where applicable. Review restrictive deletion for posted records and a genuine permitted DELETE for controlled CRUD.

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
