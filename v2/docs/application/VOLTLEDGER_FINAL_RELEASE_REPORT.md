# VoltLedger V2 application release verification

**14 December 2026, Asia/Kolkata. Verified for the local faculty demonstration.** VoltLedger runs on the pinned macOS ARM64 stack with MySQL 8.4.13. Both administrator and consumer workflows were executed through the browser on an isolated application schema. The application and its evidence are ready for the separate report workstream. [Application workspace](../../app) · [Report handoff](evidence/final/REPORT_APPLICATION_HANDOFF.md)

## Application

The administrator can manage consumer records, retire meters, enter and correct eligible readings, inspect and publish tariffs, issue bills, record payments, manage complaints and export analytics. The consumer can view their own profile, meters, readings, bills, payments and complaints, file a general or owned-bill complaint, and download owned bills and receipts. There are **14 logical pages**, **five HTTP method-and-route patterns** and **23 operations** across the fixed API allowlists. Sign-in, activation, invitation, logout and browser forms use server actions. [Page and API inventory](ACCELERATED_INVENTORY.md)

Next.js 16.5.1 and React 19.3.1 run with Node.js 24.24.0 and npm 11.21.3. The UI uses Tailwind CSS 4.3.5, shadcn/ui conventions, Lucide and Recharts 3.11.3. Zod 4.6.7 validates request boundaries. Server-only mysql2 3.26.6 uses prepared statements and a checked, bounded pool per role. PDF generation uses pdf-lib 1.17.1. A private file-based scrypt registry and opaque server-side sessions support the offline demonstration. [Pinned versions](../../app/package.json) · [Identity and security](ACCELERATED_SECURITY.md)

## Database and financial correctness

| Isolated database | Exact localhost identities | Baseline and final evidence |
| --- | --- | --- |
| `voltledger_v2_app_dev` | `voltledger_v2_app_dev_install`, `voltledger_v2_app_dev_admin`, `voltledger_v2_app_dev_consumer` | Final catalog, exact routine grants and all 300 canonical records matched. The development and production Next.js server modes both opened the two scoped pools. |
| `voltledger_v2_app_test` | `voltledger_v2_app_test_install`, `voltledger_v2_app_test_admin`, `voltledger_v2_app_test_consumer` | Initial catalog and 300 canonical records matched. Final catalog and exact grants matched after SQL and browser tests. Additional synthetic test records are retained as evidence. |

Each application schema has **seven InnoDB tables**, **42 columns**, **8 foreign keys**, **23 CHECK constraints**, **17 original indexes**, and seven unchanged certified routines. Five application-only procedures cover consumer and meter changes. Each admin runtime has ten exact EXECUTE grants. Each consumer runtime has one. Forty independent checks verified direct-write, unauthorized CALL and cross-schema denials. Both connection profiles passed three checks each, including bound queries, owner scoping and successful pool reuse after a query failure. [Application runtime](evidence/final/APPLICATION_RUNTIME.json) · [Privilege audit and EXPLAIN ANALYZE](evidence/final/RUNTIME_PRIVILEGES.json) · [Native query probes](evidence/final/NATIVE_REPOSITORY_PROBES.json)

At the 9 December academic cutoff, the 300-row baseline reconciled to **14,990.128 kWh**, **₹71,812.43 billed**, **₹44,104.63 paid**, **₹27,707.80 outstanding** and **61.4164% collection efficiency**. The browser issued a real **₹426.83** bill from **125.125 kWh** of usage. MySQL computed **₹310.00** and **₹116.83** as the two nonzero rounded slab charges. A **₹100.00** payment left **₹326.83** outstanding. Full settlement brought the balance to zero and a further payment was rejected. The independent SQL suite verified simultaneous issuance and settlement races, FK restrictions, stale updates, invalid tariff rollback, idempotent receipt replay and historical tariff integrity. [58 isolated SQL checks](evidence/final/MYSQL_INTEGRATION.json)

## Quality and release evidence

| Gate | Observed result |
| --- | --- |
| Static and unit | Formatting, lint, strict TypeScript and Webpack production build passed. **51 unit tests** passed, including the original 40. npm reported zero advisories on the locked dependency graph at verification. |
| MySQL and Chromium | **58 isolated SQL checks**, **6 mysql2 profile checks**, **3 smoke tests** and **10 live browser journeys** passed. Six additional production authentication checks exercised sign-in, logout, unauthorized API access and minimal unavailable-health response. [Browser results](evidence/final/BROWSER_RESULTS.json) · [Authentication probes](evidence/final/PUBLIC_AUTH_RUNTIME.json) |
| CRUD and access | Browser CRUD created a disposable consumer, located and read it, persisted an update, and deleted it after confirmation. A dependent consumer remained protected. A different consumer received neutral denials for four record types, both document types and a foreign-bill complaint. |
| Reports and authentic evidence | The October browser report and CSV matched an independent SQL SUM. The authorized bill and receipt were downloaded and individually rendered for review. The screenshot manifest links the live captures and the certified Workbench reference. [Screenshots](evidence/final/screens/manifest.json) · [PDF evidence](evidence/final/pdf-review/README.md) · [Workbench catalog](evidence/final/WORKBENCH_CATALOG.md) |
| Performance | Local production tests measured navigation to a visible screen on the isolated MySQL test data. All three measured p95 values met the three-second target. [Latency measurements](evidence/final/BROWSER_PERFORMANCE.json) |
| Preservation | Read-only comparisons matched all six protected database catalogs and fingerprints, 325 byte-identical protected files and both certified ZIPs. The two application planning updates were already tracked at entry to the final check. ZIP integrity and Git whitespace checks passed. This application work made zero changes under `v2/report/`. [Preservation](evidence/final/PRESERVATION.tsv) |

## Demonstration and limitations

The local demonstration is ready after the operator creates or selects a development application administrator through the hidden local prompt and activates the synthetic consumer in a separate browser profile. MySQL accounts and private profiles are already configured. The 6-minute and 3-minute scripts use a unique meter and receipt for each run. A destructive reset requires separate authorization and a verified backup. The demo uses loopback HTTP, single-process sessions and an owner-only registry. External deployment, multi-instance identity, MFA, real payment processing and additional complaint history remain outside release scope. [Demo launcher, safe reset and scripts](ACCELERATED_DEMO.md) · [Viva guide](ACCELERATED_VIVA.md) · [Known limitations](ACCELERATED_LIMITATIONS.md)
