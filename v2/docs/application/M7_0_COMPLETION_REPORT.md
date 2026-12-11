# M7.0 completion report

**11 December 2026, Asia/Kolkata.** The V2 application architecture and baseline audit is complete. The proposed two-portal design uses the certified V2 database, a modular Next.js application and an explicitly approved authentication boundary. Implementation readiness is gated by app workspace approval, app-only database provisioning, the identity decision and the app-only CRUD routine scope.

## Actual repository and baseline

The repository contains a certified database implementation, verified synthetic seed, executed SQL portfolio, diagram and normalization assets, and an R9 submission archive. The workspace contains no application source, dependency manifest/lockfile, installed app dependencies or application runtime configuration. The original V1 proposals remain source history; their account/invitation model, surrogate readings, tariff header/line storage, historical actor/event tables and payment behavior are incompatible with the V2 application. Reuse the V2 routine contracts, explicit SQL and test/reference fixtures. [Repository and V1/V2 audit](M7_0_BASELINE_AUDIT.md)

| Fresh M7.0 control | Result |
| --- | --- |
| Three V1 databases | All three matched D2/D9 metadata and row fingerprints. Each retained 13 tables and 532 rows. |
| Three V2 databases | Each matched the 111-row R9 catalog, including procedure bodies, the generated BILL column and index inventory, and all seven R4 table fingerprints. Each retained 300 records. |
| Fresh independent billing | Using the approved R4 read-only SQL and Python Decimal verifier, each V2 snapshot passed 126 assertions with zero violations and matched 72 bills and 288 slab results. No write-based case was rerun. |
| Finance | 14,990.128 kWh; INR 71,812.43 billed; INR 44,104.63 paid; INR 27,707.80 outstanding; 61.4164% collection efficiency. These are cutoff-based verification references. |
| Protected work and Git | Compared before/after hashes for **314 pre-existing files** outside the new doc directory, including V1/V2 migrations, data, tests, evidence, documentation and all packages. The six read-only baseline snapshots matched before and after. All 16 original V1 artifacts and ZIP, and all 16 R9 V2 files and ZIP matched their established inventory. The pre-existing duplicate V1 folder was preserved. `git diff --check` passed and the Git index stayed clean. |

The certified V2 model is **seven conceptual entities and seven InnoDB tables**. It has six strong entities and one weak entity, 42 physical columns, 7 PKs, 6 AKs, 13 candidate keys, 8 FKs, 23 enforced CHECKs and 17 original indexes. All relations satisfy 3NF under the approved FDs. Logical proof, concurrent write tests, assessed query outputs, index experiment, screenshots and exact-file replay were reviewed as retained R1–R9 evidence. [R9 certification](../evidence/V2_FINAL_SUBMISSION_REPORT.md) · [R8 normalization checks](../evidence/R8_DOCUMENT_VERIFICATION.md)

## Application decisions and readiness

- **Architecture.** One Next.js App Router monolith with protected server pages and Route Handlers using the same typed services, explicit parameterized SQL and mysql2 pools. Proposed pins follow verified package engine and peer metadata. Clean install, build and framework runtime compatibility are M7.1 checks.
- **Authentication.** Recommend local OIDC for offline demo using a dedicated Keycloak realm and operator-verified owner binding. Hosted OIDC, local vault-backed credentials and model extension were evaluated. Provider and storage profile, account provisioning, binding registry and session policy await explicit approval.
- **Database integration.** Call approved routines for protected reading, tariff, bill, payment and complaint changes. Preserve stored charge, generated closing month, certified arithmetic, transaction ownership and locks. Derive itemization, receivables and reports in exact queries. Six proposed consumer/meter routines need app-only release and narrow grants. Continue to keep the seven tables and 42 columns intact.
- **Isolated development and testing.** Propose `voltledger_v2_app_dev` and `voltledger_v2_app_test`, plus separate scoped credentials, a portfolio-derived bootstrap and explicit protected-name/server/identity guards. Operator approval is required before provisioning.
- **Coverage.** **47 API operations** (5 identity, 29 admin, 13 consumer) and **29 page routes** (3 shared, 15 admin, 11 consumer). All five rubric outcomes are mapped to existing evidence and future capture gates. CO5 still requires actual implemented UI workflows and later recorded verification. The roadmap contains 19 named gates including M7.0, with each later gate requiring explicit approval.

Risks include wrong-schema startup, unauthorized cross-consumer reads or file downloads, scoped CRUD gaps, identity mapping and offboarding, money and date drift, end-to-end evidence gaps and dependency changes. Unverified roster, guide and institutional approval fields remain required inputs for the separate full course report. The revised intermediate deadline and official Drive destination are handoff facts still outstanding. [Application decision and risk log](APPLICATION_DECISION_LOG.md)

## Delivered planning documents

| Document | Purpose |
| --- | --- |
| [M7_0_BASELINE_AUDIT.md](M7_0_BASELINE_AUDIT.md) | Repository and host inventory, V1 differences and baseline verification |
| [APPLICATION_REQUIREMENTS.md](APPLICATION_REQUIREMENTS.md) | Portal features, measurable non-functional requirements and scope |
| [APPLICATION_ARCHITECTURE.md](APPLICATION_ARCHITECTURE.md) | Runtime layers, workspace proposal and dependency compatibility |
| [AUTHENTICATION_DECISION.md](AUTHENTICATION_DECISION.md) | Identity options, recommendation, sessions and access rules |
| [DATABASE_INTEGRATION_PLAN.md](DATABASE_INTEGRATION_PLAN.md) | Feature/SQL and privilege map, financial invariants and routine gaps |
| [API_CONTRACTS.md](API_CONTRACTS.md) | Request and response schemas and all 47 protected or identity operations |
| [UI_UX_ARCHITECTURE.md](UI_UX_ARCHITECTURE.md) | Two shells, interaction design, and all 29 page routes |
| [APPLICATION_TEST_STRATEGY.md](APPLICATION_TEST_STRATEGY.md) | Isolation, test case families and reproducible demonstration reset |
| [APPLICATION_MASTER_PLAN.md](APPLICATION_MASTER_PLAN.md) | Sequence, deliverables, acceptance, evidence and approval gates |
| [APPLICATION_ACADEMIC_TRACEABILITY.md](APPLICATION_ACADEMIC_TRACEABILITY.md) | CO1–CO5 evidence and full report obligations |
| [APPLICATION_DECISION_LOG.md](APPLICATION_DECISION_LOG.md) | Verified decisions, proposals and unresolved risks |
| M7_0_COMPLETION_REPORT.md | This checkpoint report |

## Acceptance and next gate

| M7.0 exit check | Result |
| --- | --- |
| Inspect workspace, original faculty requirements, V1 plan and R0–R9 baseline | Passed |
| Verify protected DBs and artifacts with read-only comparisons and distinguish retained evidence | Passed |
| Document both portals, exact SQL integration, application-only gaps, API and page inventories | Passed |
| Evaluate compatible stack, secure auth options, isolation, calendar and exact money | Passed as planning; implementation approvals and verification remain at their named gates |
| Document academic coverage, sequence and risks; check document links, cross-references and Git consistency | Passed. Checked 87 local links, inventory counts, unique method-route pairs and DB mapping coverage. |
| Preserve scope | Planning Markdown only. No dependency install, database writes, migration or seed execution, provisioning, privilege changes, app implementation, commit, push or deployment. |

**Recommended M7.1 scope for approval** is limited to the version-pinned app workspace, safe ignored environment configuration, reproducible lint/typecheck/test/build smoke checks and documented protected-target guards. Confirm the proposed workspace/toolchain at M7.1. Approve creation and grants separately before any provisioning, approve identity architecture before M7.3, and approve app-only consumer/meter write guards before M7.4. [M7.1 acceptance plan](APPLICATION_MASTER_PLAN.md#ready-scope-for-m71)
