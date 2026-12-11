# VoltLedger V2 application requirements

**Proposed for approval.** The faculty problem concerns inaccurate meter-reading and slab bills and inadequate tracking of payments and complaints. The application extends the seven-relation R9 release with usable, authenticated administrator and consumer workflows. The certified package is the reference for calculations, model and examples. [Faculty problem statement](../../../docs/references/problem-statement.png) · [Course requirements](../../../docs/references/project-requirements.png) · [R9 baseline](M7_0_BASELINE_AUDIT.md)

## Functional requirements

| ID | Actor and operation | Demonstrable acceptance |
| --- | --- | --- |
| FR01 | Both portals sign in through the approved identity provider, enter their role's portal and sign out. | Admin and two separately mapped consumers authenticate. Expired, revoked, unknown or wrong-role sessions fail. |
| FR02 | Administrator dashboard, search and pagination | View database-derived consumer/meter counts, billed and collected amounts, outstanding and overdue context, recent activity and action links. UI displays metric period and cutoff. Approved filters, stable sorting and bounded pagination work on empty and populated data. |
| FR03 | Administrator consumer Create, Read, Update, Delete | Register a consumer profile, find it, edit contact details and delete an eligible, unused record with confirmation. Separately demonstrate FK-protected deletion, duplicate reference and stale edit. Use inactivation to retain historical consumers. |
| FR04 | Administrator meter management | Register a meter to an eligible consumer, filter and inspect its history, and retire it safely. Fixed ownership, installed date and meter number remain stable; a new installation receives its own record. |
| FR05 | Administrator reading management | Add first-of-month cumulative readings and correct an existing unbilled boundary. Show exact DECIMAL scale, neighbor checks, equality, invalid chronology and rejection when either bill role uses the observation. |
| FR06 | Administrator tariff management | Inspect published schedules and their derived band bounds. Preview and submit one complete progressive schedule. Enforce publication order, full schedule, cutoff and immutability. Any browser draft is transient. |
| FR07 | Administrator billing, inspection and receivables | Issue one bill for a meter and completed month, handle missing boundaries or duplicates, inspect bands and exact posted total, filter bills by payment status and overdue flag. Read and export the verified bill. |
| FR08 | Administrator simulated ledger accounting | Record a partial or complete payment with a receipt reference, see the current balance and receipt, reject overpayment or conflicting reference and demonstrate a safe exact replay. |
| FR09 | Administrator case processing | List and filter complaints, read case and owned context, advance OPEN or IN_PROGRESS using expected status and resolve with a note. Show stale or terminal-state conflict. |
| FR10 | Consumer profile, meters and dashboard | After authentication, see own profile, meters, up-to-date balance and outstanding summaries, recent bills, usage and open cases. History remains accessible only while the identity binding is active. |
| FR11 | Consumer usage, bills, statements and receipts | Browse own monthly consumption and bills, view exact charges, balances, status, and payments, and download own bills and receipts. Tampered identifiers reveal neither data nor the existence of a record outside the current scope. |
| FR12 | Consumer complaints | Submit a general case or an owned bill case and see only own complaints, current status and terminal notes. Reject cross-owner bill links and mismatched request fields. |
| FR13 | Administrator analytics and reports | Compare monthly usage, issuance, receipt revenue and outstanding figures at documented grains and cutoffs. Provide a bounded CSV export and data tables for the plotted figures. |

## Quality requirements

| ID | Requirement and testable target |
| --- | --- |
| NFR01 | **Exactness.** DECIMAL and typed date round trips preserve scale and meaning. Derived balances and band totals reconcile to the posted bill at a fixed verification cutoff. |
| NFR02 | **Security.** HTTPS, verified server sessions, per-operation authorization, active one-to-one binding, scope-first filters, strict validation, CSRF controls for browser mutations, prepared values, private downloads and sanitized errors and logs. Exercise at least two consumer identities and an administrator. |
| NFR03 | **Reliability.** One transaction owner for each mutation. Recover only where exact outcomes or equivalent idempotent retries can be proven. Test pool exhaustion, downstream unavailability, lost responses and the certified contention cases. |
| NFR04 | **Responsiveness.** Measure the inherited local single-user p95 target of at most 3 seconds for list filtering, bill detail and dashboard on the declared fixture and environment. Reports and downloads have separate bounded timeout and row limits. Measurements remain pending implementation. |
| NFR05 | **Usability and accessibility.** Keyboard flow, visible focus, labelled controls, readable data and currency, equivalent tabular chart access, responsive navigation and WCAG 2.2 AA targets. Verify with browser automation and manual checks. |
| NFR06 | **Maintainability and reproducibility.** Strict types, readable checked-in SQL, standalone integration fixtures, versioned lockfile and exact environment/identity guards. Record variants and keep data generation deterministic. |
| NFR07 | **Preservation.** Application work uses explicitly approved isolated schemas and credentials. Certified archives, fixtures, scripts, diagrams, documents and databases stay frozen. |

## Product boundaries

The administrator records simulated ledger payments and the consumer views settlements and receipts. Billing uses cumulative monthly readings and progressive slab prices. Account provisioning is an approved operator workflow. Tariff and billed readings are historical facts with guarded changes. Scope includes application-backed CRUD, owner-scoped reads, documented reports and authentic academic evidence. Fixed charges, live utility integrations, external payment gateways, meter transfers, in-portal credential enrollment, receipt editing, refunds, complaint reopening, AI, IoT, blockchain and application microservices are outside the release. The five course outcomes remain tracked in the [academic crosswalk](APPLICATION_ACADEMIC_TRACEABILITY.md).
