# VoltLedger Project APEX release report

**14 December 2026, Asia/Kolkata. Verified for the local faculty demonstration.** APEX preserves the earlier V2 release and its academic evidence at the baseline revision while upgrading the live application in `v2/app`. Both roles were exercised in the production build on the isolated MySQL test database. The development launcher opened both verified scoped pools. [Baseline](APEX_BASELINE.md) · [Demo guide](APEX_DEMO_GUIDE.md)

## What changed

| Area | V2 baseline | APEX release |
| --- | --- | --- |
| Product entry | A small sign-in panel | Product landing with genuine APEX preview, distinct role entry links, and a consistent invitation and password interface |
| Workspace | Static sidebar and light styling | Grouped active navigation, collapsing desktop rail, modal mobile navigation, light/dark/system themes, local table density, and responsive financial layouts |
| Dashboards and reporting | SQL-backed summary and monthly table | A bounded billing-period selector, role-specific account overview, themed charts with tabular alternatives, reports with receipt-month and opening-month distinctions, and derived attention |
| Operations | Verified CRUD, bills, payments and complaints | Guarded operations retained, with linked record views, sorting, filters, administrator CSV, a reading timeline, historical tariff simulation, issuance eligibility, settlement context and bill-linked complaint entry |
| Discovery and documents | Individual area searches and basic PDFs | Keyboard command palette, owner-scoped record search, and branded bill and receipt PDFs with embedded Noto Sans and selectable rupee symbols |

The 17 logical pages comprise three public pages, the role-based dashboard, eight record areas, invitations, reports, attention, billing eligibility and tariff simulation. The existing ledger, reports, health and download endpoints retain their contracts. New `GET /api/search` and `GET /api/export/{area}` add one scoped search operation and seven administrator CSV variants. The final count is seven HTTP method-and-route patterns and 31 allowlisted operations. Browser forms still use the existing server actions and guarded routines. [Inventory and checks](APEX_FEATURE_MATRIX.md)

## Implementation boundaries

Node.js 24.24.0, npm 11.21.3, Next.js 16.5.1, React 19.3.1, TypeScript 6.0.3, Tailwind 4.3.5, MySQL 8.4.13, mysql2 3.26.6, Recharts 3.11.3, Zod 4.6.7 and pdf-lib 1.17.1 retain the baseline pins. APEX adds `@pdf-lib/fontkit@1.1.1` for exact local PDF font embedding and `axe-core@4.11.1` as a development-only browser audit dependency. The retained tree reported zero advisories in npm’s check. [Pinned dependencies](../../../app/package.json) · [Advisory audit](../evidence/apex/dependency-audit.json)

Financial writes remain with the certified procedure layer. The simulator independently projects the same tariff formula through MySQL DECIMAL, with the exact example reconciling at **125.125 kWh**, **₹426.83 billed**, **₹326.83 outstanding after a ₹100.00 receipt**, then zero after full settlement. Month selection follows the application’s Asia/Kolkata calendar and payment timestamps retain UTC. [SQL integration](../evidence/apex/mysql-integration.json) · [Ownership and security](APEX_SECURITY_AUDIT.md)

## Release checks

| Gate | Result |
| --- | --- |
| Build and static | Formatting, lint, strict typecheck and the Webpack production build passed. |
| Application tests | **54 unit tests**, **3 smoke tests**, **6 database profile checks**, and **14 live Chromium journeys** passed. The live suite reported zero unexpected page or console errors. |
| Database and recovery | **58 SQL integration checks**, **40 runtime denials** and **7 production authentication and recovery probes** passed. |
| Accessibility and visual | The sampled mobile dark consumer register showed zero axe violations. Both roles passed mobile navigation and keyboard tests. The administrator viewport checks covered 360, 390, 768, 1024, 1280, 1440 and 1920 CSS pixels. The evidence contains **29 reviewed browser captures**, two launcher captures and two rendered, authorized billing documents. |
| Performance | Navigation p95 was **837 ms** for consumer search, **838 ms** for bill detail and **868 ms** for the dashboard. Public loopback samples measured **64 ms mobile** and **32 ms desktop** LCP with **0 CLS** in each test. See the measured conditions and population in the performance report. |
| Preservation | All six protected database fingerprints, both certified ZIP hashes, both original 300-row application cohorts and both application catalogs matched the before-and-after audit. The frozen 7-table, 42-column model retains the eight foreign keys, 23 CHECK constraints, 17 original indexes and original routines. No repository changes touched `v2/report/`, certified database source or the historical release evidence. |

[Test results](../evidence/apex/browser-results.json) · [Runtime denials](../evidence/apex/runtime-denials.json) · [Recovery](../evidence/apex/production-auth.json) · [Visual QA](APEX_VISUAL_QA.md) · [Performance](APEX_PERFORMANCE_REPORT.md) · [Before](../evidence/apex/database-before.json) · [After](../evidence/apex/database-after.json)

## Deferred and known limits

Batch billing, a complaint board, saved report filters and PDF export for aggregate reports are deferred. Multi-period comparison is available as a dated monthly series with CSV export. A separate two-window comparison and expanded analytics are future work. The local identity registry remains single-process. Search looks at the latest 500 authorized candidates per entity, while operational tables support direct filters and detail links. The classroom application has no external payment gateway or notification delivery. The latency and accessibility checks describe the measured local runs and sampled views.

Use `python3 scripts/local.py start development`, or add `--port 4342` if port 3000 is occupied. The final APEX evidence is separate from the existing report workspace. [Report-ready handoff](../evidence/apex/APEX_REPORT_HANDOFF.md) · [Demo and rehearsal](APEX_DEMO_GUIDE.md) · [Viva guide](APEX_VIVA_GUIDE.md)
