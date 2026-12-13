# Application decision log

**Checkpoint M7.1, 13 December 2026.** Verified constraints describe existing work. Proposals below await the indicated approval. The frozen R0–R9 records remain in the original log and V2 master plan. [M7.1 completion](M7_1_COMPLETION_REPORT.md) · [Project decision log](../../../docs/planning/DECISION_LOG.md) · [R9 certification](../evidence/V2_FINAL_SUBMISSION_REPORT.md)

| ID | Status | Decision and reason | Approval / proof |
| --- | --- | --- | --- |
| D01 | Verified baseline | V2 is authoritative. Seven product relations and 42 columns are the frozen academic contract. All six existing databases and certified packages are protected. | [Baseline audit](M7_0_BASELINE_AUDIT.md). Any future model amendment requires explicit academic and implementation approval. |
| D02 | Scaffold verified | Single Next.js application under `v2/app/`, pinned Node/npm and strict TypeScript. The proposed APIs, services and repositories remain gated. | M7.1 verified clean installs, strict peer resolution, lint, tests and production build/start. [Architecture](APPLICATION_ARCHITECTURE.md) |
| D03 | Target names approved in principle | Separate development and test schemas with explicit server-only target validation and proposed scoped accounts. | M7.1 verified guard behavior. Confirm provisioning, installer and runtime grants before the M7.2 operator step. [Exact proposal](M7_2_DATABASE_PROVISIONING_PLAN.md) |
| D04 | Proposed, approval required | Local OIDC provider for offline demo, bound by immutable verified issuer/subject and active registry role. Opaque app session with recommended expiry and revocation. | Agree provider/storage profile, operator provisioning and role/binding lifecycle before M7.3. Check whether faculty documentation needs a note about IdP infrastructure. [Authentication decision](AUTHENTICATION_DECISION.md) |
| D05 | Proposed, approval required | Six app-only guarded consumer/meter routines, stable references and confirmed unused delete. Runtime receives enumerated procedure access and SELECT, preserving existing business guards. | Approve routine scope and exact grants at M7.4. Verify stale edit, FK-protected delete, binding reuse and race cases. [Guard plan](DATABASE_INTEGRATION_PLAN.md) |
| D06 | Proposed | Preserve exact decimal strings, local business dates and UTC instants. Read-derived slab breakdown and settlement figures reconcile against the posted bill. Use a server-only classroom report date. | Confirm demo/run cutoff policy and exact labels before capture; verify through VT05 and VT10. [Financial plan](DATABASE_INTEGRATION_PLAN.md#exact-finance-and-calendar) |
| D07 | Proposed | Administrator records academic ledger payments; consumers read own statements and receipts and file cases. Mutable financial revisions and an expanded history model stay outside scope. | Confirm portal boundary with M7.0 review. Prove role and scope enforcement in M7.3 and each vertical slice. [Requirements](APPLICATION_REQUIREMENTS.md) |
| D08 | Proposed | Require scoped PDF and bounded CSV generation after core portal queries, with safe server rendering, verified ownership and output parity. | Choose rendering dependency and export limits in M11. [API contracts](API_CONTRACTS.md) |
| D09 | Pending fact | Full course reporting requires verified roster, USNs, guide/designations and institutional approval fields. The intermediate V2 deadline and official delivery destination remain unconfirmed. | Confirm identities with the user/faculty before M14 and determine handoff details separately. [Academic crosswalk](APPLICATION_ACADEMIC_TRACEABILITY.md) |
| D10 | Verified for M7.1 | Use Next.js's supported Webpack mode. The pinned Turbopack PostCSS worker could not bind its internal socket on the verification host. Retain ESLint 9.39.5 for the peer constraints of the selected Next.js preset. | Webpack passed local dev and production checks. Revisit ESLint support and preset peer ranges before release. [M7.1 evidence](M7_1_COMPLETION_REPORT.md) |

## Risks and completion gates

| Risk | Mitigation and next checkpoint |
| --- | --- |
| R1. Wrong MySQL target or reusable bootstrap pointed at a certified schema. | Exact names, account and server checks before setup plus restricted credentials and a disposable test target. Verify negative scope cases at M7.2. |
| R2. Provider or mapping is unavailable offline, duplicates subject ownership, or leaves active sessions after revocation. | Single-source operator-controlled mapping, collision checks, revocation and bounded provider freshness, synthetic accounts and offline rehearsal at M7.3. |
| R3. Missing CRUD guards tempt overly broad runtime grants. | Implement app-only named routines after M7.4 approval. Prove allowed calls and denied direct DML. |
| R4. Monetary drift, stale balances or multiplied aggregate rows. | SQL DECIMAL scale, exact strings, appropriate query grains, fixed baseline plus live-cutoff checks at M9.4, M11 and M13. |
| R5. Ownership bypass or disclosure through exports, reports, cached output or errors. | Role and SQL scope checks per entry point, no-store private data, explicit projection and two-consumer tests in M7.3, M10, M11 and M13. |
| R6. Version releases or platform/toolchain drift. | M7.1 pinned a reproducible tree. ESLint 9 is deprecated and remains compatible with the tested preset. Review an updated compatible lint configuration and recheck advisories and peers before release. |
| R7. Report ends up mixing V1 schema, invented UI evidence or current data with the academic cutoff. | Use R9 baseline, actual app artifacts, explicit cutoff labels and the M14 document audit. |
| R8. Reference reuse or deletion races with identity provisioning. | Keep retired bindings reserved, serialize mapping changes with delete availability, and require FK/control tests before enabling bound-profile actions. Verify at M7.3/M7.4. |
| R9. Constraint/optimistic-lock guarantees differ by endpoint. | Use locked expected-state comparison where planned. The existing reading correction retains certified last-valid-write behavior; describe it and test billing-pin concurrency. |

No decision recorded as proposed authorizes provisioning, privilege changes, dependency installs or deployment. Keep approval boundaries explicit in each milestone. [Milestone roadmap](APPLICATION_MASTER_PLAN.md)

## Accelerated application decisions · 13 December 2026

| ID | Decision | Verification |
| --- | --- | --- |
| A01 | Use the two explicitly approved isolated schemas, one installer and two runtime roles per schema. Preserve the certified catalog and add only five application routines. | Catalog and fingerprints matched both bootstraps. Each runtime receives only its named procedure grants. |
| A02 | Select the private local identity registry for this demonstration. It avoids running a separate identity platform and supports offline activation, role scoping, and local revocation. | [Implemented controls and tradeoffs](ACCELERATED_SECURITY.md). The prior OIDC proposal remains archived in the decision record. |
| A03 | Reuse certified reading, tariff, billing, payment and complaint procedures. MySQL computes all authoritative financial decimal values. The client converts strings to chart coordinates only. | [Isolated SQL integration evidence](evidence/final/MYSQL_INTEGRATION.json). |
| A04 | Retire meters and lock their owner, installation and original identifier. For consumer updates require an optimistic revision and serialized row lock. Protect canonical and referenced consumers from deletion. | [Application SQL](../../app/database/001_app_operations.sql). |
| A05 | Publish both a live reporting mode and an explicit academic cutoff. Use the live date during billing and payment demonstrations so submitted payments appear immediately. | Certified reference is 9 December 2026 EOD Asia/Kolkata. |
