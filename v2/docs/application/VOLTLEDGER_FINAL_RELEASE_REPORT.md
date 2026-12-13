# VoltLedger V2 application release verification

**13 December 2026, Asia/Kolkata. Release verification in progress.** Application source is in [v2/app](../../app). The isolated database, frontend source, SQL integration and public production builds are available. The private application profiles still require successful MySQL authentication before live browser and runtime verification can be completed.

## Implementation

VoltLedger has an administrator portal for consumer CRUD, meters and retirement, monthly observations and correction, tariff publication, bill issuance and decomposition, payments and complaints. The consumer portal has a scoped overview, profile, meters, readings, bills, payments and complaint filing. Both bill and receipt downloads are scoped. The administrator can export a monthly CSV. The app exposes 14 logical pages and five API method-and-route patterns. [Exact inventory](ACCELERATED_INVENTORY.md)

Next.js 16.5.1 and React 19.3.1 run under Node.js 24.24.0. The UI uses Tailwind CSS 4.3.5, shadcn/ui conventions, Lucide and Recharts 3.11.3. Server operations use Zod 4.6.7 and mysql2 3.26.6. PDF generation uses pdf-lib 1.17.1. Identity uses an ignored, private local scrypt registry and short-lived opaque server sessions. The installer and runtime accounts are distinct. [Exact dependency versions](../../app/package.json) · [Identity and security](ACCELERATED_SECURITY.md)

## Database verification

| Database | Role credentials | Verified baseline |
| --- | --- | --- |
| `voltledger_v2_app_test` | `voltledger_v2_app_test_install`, `voltledger_v2_app_test_admin`, `voltledger_v2_app_test_consumer` | Catalog and 300-row fixture matched at initial bootstrap. Synthetic integration rows were added afterward. |
| `voltledger_v2_app_dev` | `voltledger_v2_app_dev_install`, `voltledger_v2_app_dev_admin`, `voltledger_v2_app_dev_consumer` | Certified catalog and 300-row fixture matched. |

All accounts are localhost-only. Local native login paths and exact grants passed after provisioning. Each isolated schema has seven InnoDB tables, 42 columns, the original 8 FKs, 23 CHECKs and 17 indexes. Its seven certified routines are unchanged. Five app-only procedures implement guarded consumer and meter writes. Admin runtime has ten procedure-specific grants per database and consumer runtime has one. An independent run verified 40 cross-schema, direct-write and unauthorized-call denials across the four runtime accounts. Four native prepared probes executed the actual dashboard, list, monthly report and slab statement projections. Native testing identified the integer parameter requirement for LIMIT/OFFSET, and the application now binds its offset as an unsigned MySQL integer. [Query probes](evidence/final/NATIVE_REPOSITORY_PROBES.json) [Runtime privileges and owner-scoped EXPLAIN ANALYZE](evidence/final/RUNTIME_PRIVILEGES.json)

The frozen R4 cohort yielded 14,990.128 kWh, ₹71,812.43 billed, ₹44,104.63 paid, ₹27,707.80 outstanding and 61.4164% collection efficiency. Independent Decimal verification matched the canonical results through both app schemas. A separate isolated issue-and-settle test calculated a ₹426.83 slab bill and verified partial payment, receipt retry, full settlement and overpayment rejection. [Integration evidence](evidence/final/MYSQL_INTEGRATION.json)

## Verification status

| Gate | Actual result |
| --- | --- |
| Git, protected databases and packages | Six certified database catalogs and fixture fingerprints passed read-only comparison. Both ZIP hashes and integrity checks passed. The 327-file protected inventory was byte-matched. Work stayed outside the report workstream. [Preservation log](evidence/final/PRESERVATION.tsv) |
| Constraints, SQL permissions and concurrency | 58 integration checks passed. Runtime DML, consumer admin calls, 21 schema access attempts, stale writes, duplicate issuance, invalid tariffs and overpayment were rejected. [SQL results](evidence/final/MYSQL_INTEGRATION.json) |
| Static and unit verification | Lint, strict typecheck, formatting and Webpack production build passed. The current unit suite has 51 passing tests. npm's production and full lockfile audit reported zero advisories at verification. |
| Chromium smoke | Three existing smoke journeys and six database-independent production authentication checks passed. The latter used real scrypt sign-in and verified logout and access denial. The production home, login and account activation pages were captured and visually reviewed. [Production authentication](evidence/final/PUBLIC_AUTH_RUNTIME.json) [Public screenshots](evidence/final/screens/manifest.json) |
| Application runtime and live browser coverage | Both private runtime profiles need authentication. Four saved runtime credentials received MySQL error 1045 in the native direct-profile check, while all login paths were accepted. The J01–J10 suite is written and awaiting successful runtime access. |
| Demo and handoff | [Launch, reset and demonstration scripts](ACCELERATED_DEMO.md) · [Viva guide](ACCELERATED_VIVA.md) · [Live report handoff](evidence/final/REPORT_APPLICATION_HANDOFF.md) |

## Release decision

Final certification requires live mysql2 runtime verification for both profiles, all critical Playwright journeys, reviewed database-backed browser screenshots and an authorized document download check. An external deployment and advanced identity administration are outside this local academic release. Local authentication limits and lifecycle choices are recorded in the [security review](ACCELERATED_SECURITY.md).
