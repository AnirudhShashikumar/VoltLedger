# Proposed V2 application architecture

Use a single Next.js App Router application under the proposed `v2/app/` workspace. The browser and server share typed contracts. MySQL remains the authority for relational integrity and business writes. A separate identity provider is proposed, subject to approval. The product is a modular monolith with separate admin and consumer route groups, one server-side application boundary and explicit SQL.

```mermaid
flowchart LR
    Admin["Admin browser"] --> App["Next.js App Router"]
    Consumer["Consumer browser"] --> App
    App --> Entry["Server pages and Route Handlers"]
    Entry --> Policy["Session, role and ownership policy"]
    App <-->|"OIDC redirects and server exchange"| IdP["Approved identity provider"]
    Policy --> Service["Billing, ledger, customer, case and reporting services"]
    Service --> SQL["SQL repositories and connection pools"]
    SQL --> Reads["Bound SELECTs"]
    SQL --> Routines["Certified guarded writes"]
    Reads --> MySQL["Seven MySQL/InnoDB tables"]
    Routines --> MySQL
```

## Layers and runtime

| Boundary | Responsibility |
| --- | --- |
| Browser | Server-rendered first view with interactive components for filters, forms, dialogs and charts. Client components receive typed DTOs and invoke same-origin Route Handlers for browser actions. |
| Entry points | Node.js Route Handlers implement the HTTP contract. Server Components call protected services directly without an internal HTTP hop. Each entry point uses the same role, ownership and error behavior. Proxy routing is a navigation convenience. |
| Identity and policy | Validate active sessions, allowlisted role and immutable identity binding. Require authorization before every protected read, action, export and attachment. Scope queries using a typed principal whose consumer ID was resolved server-side. |
| Services | Orchestrate one command or consistent read, enforce action policy and validate returned DB types. Separate modules for consumer/meter, metering, tariff, billing, payments, complaints and reports share security, date and error contracts. |
| Repositories | Keep readable, parameterized statements and projections in server-only modules. `mysql2/promise` runs prepared values. Dynamic sort and filter SQL uses fixed server-side clauses. |
| Persistence | MySQL 8.4.13 R3 constraints and guarded operations on approved app-only schemas. Selects use deterministic joins and projections. Services use the approved definer calls for guarded writes. |
| Pool and output | Long-running Node process with a small bounded pool per granted service identity, starting with five connections, bounded wait queue and health checks. On checkout verify expected schema/account, UTC and integrity settings. Release only clean connections and destroy on unknown transaction state or timeout. Return safe error codes and request IDs. Restrict diagnostics to redacted metadata. |

Within the workspace, `src/app/` holds route groups, layouts and API, `src/server/` holds environment, pool and policy code, `src/modules/` holds domain services, repositories/SQL and DTO mappings, `src/components/` holds shared UI, and `tests/` holds integration and E2E suites. Keep shared contracts browser-safe. Enforce server-only import boundaries for config, credentials and SQL. Authenticated pages, responses and downloads are dynamic and private/no-store. Mutations re-fetch affected records. [Next.js App Router](https://nextjs.org/docs/app) · [mysql2 prepared statements](https://sidorares.github.io/node-mysql2/docs/documentation/prepared-statements)

Use checked-out connections for routine calls and multi-query snapshots. Drain all CALL result sets and validate row shapes. Each mutation or read snapshot has one transaction owner. Bound inputs, request duration, queries and PDF/CSV output. Avoid shared cache keys for owned data. Readiness checks exercise identity, schema and connectivity through an internal interface. [Database integration plan](DATABASE_INTEGRATION_PLAN.md) · [HTTP contracts](API_CONTRACTS.md)

## Proposed version baseline

Read-only public package registry, release-index and engine/peer metadata reviewed on 11 December 2026. The versions below are compatible by declared metadata. Clean installation, lock resolution and smoke tests remain M7.1 exit checks. The host currently has Node.js **24.14.1** and npm **11.11.0**. Prefer the reviewed 24.x LTS patch line for the app workspace.

| Component | Candidate exact release | Compatibility and role |
| --- | --- | --- |
| Node.js / npm | **24.24.0 / 11.21.3** | 24.x LTS patch dated 7 December 2026 and bundled npm. Satisfies the selected framework, test runner, styling tooling and Vite engines. [Release index](https://nodejs.org/dist/index.json) · [Node release schedule](https://nodejs.org/en/about/previous-releases) |
| Next.js / React / React DOM | **16.5.1 / 19.3.1 / 19.3.1** | Next requires Node ≥20.9 and accepts React 19. Match React/DOM directly. App Router and Route Handlers use the Node runtime. [Next.js registry](https://registry.npmjs.org/next/16.5.1) · [React DOM registry](https://registry.npmjs.org/react-dom/19.3.1) |
| TypeScript / ESLint / Next lint config | **6.0.3 / 9.39.5 / 16.5.1** | The Next lint config and TypeScript-ESLint accept TypeScript below 6.1. Use `strict`, `noUncheckedIndexedAccess` and explicit lint CLI. TypeScript 7 falls outside the reviewed range. Node types **24.19.5**, React types **19.3.3**, React DOM types **19.3.0**. [Next lint metadata](https://registry.npmjs.org/eslint-config-next/16.5.1) · [TypeScript-ESLint metadata](https://registry.npmjs.org/typescript-eslint/8.75.0) |
| Tailwind / Tailwind PostCSS / shadcn CLI | **4.3.5 / 4.3.5 / 4.24.1** | Match Tailwind and plugin. PostCSS **8.5.23** aligns with Next. shadcn generates React 19/Tailwind 4 source components; review generated registry dependencies before locking. [Tailwind and React 19 guidance](https://ui.shadcn.com/docs/tailwind-v4) · [shadcn registry](https://registry.npmjs.org/shadcn/4.24.1) |
| Icons / chart components | **lucide-react 1.89.0 / Recharts 3.11.3 / react-is 19.3.1** | Lucide and Recharts accept React 19. Match the react-is peer to React. Pair every chart with a data table. [Lucide metadata](https://registry.npmjs.org/lucide-react/1.89.0) · [Recharts metadata](https://registry.npmjs.org/recharts/3.11.3) |
| MySQL / mysql2 / Zod | **8.4.13 / 3.26.6 / 4.6.7** | Certified MySQL version, prepared SQL with exact DECIMAL strings, strict input and runtime DB validation. [mysql2 metadata](https://registry.npmjs.org/mysql2/3.26.6) · [Zod metadata](https://registry.npmjs.org/zod/4.6.7) |
| Vitest / Vite / Playwright Test | **5.1.2 / 8.4.2 / 1.65.2** | Vitest's Node 24 line and Vite 8 peer match. Next accepts this Playwright release. Pin Playwright browser revisions. [Vitest metadata](https://registry.npmjs.org/vitest/5.1.2) · [Vite metadata](https://registry.npmjs.org/vite/8.4.2) · [Playwright metadata](https://registry.npmjs.org/@playwright%2ftest/1.65.2) |
| OIDC client, conditional | **openid-client 6.9.1** | Server-side code exchange and PKCE. Provider and session storage await approval. [Client metadata](https://registry.npmjs.org/openid-client/6.9.1) · [Client documentation](https://github.com/panva/openid-client) |

At M7.1 recheck maintenance and advisories, capture exact resolved peer constraints and run clean install, typecheck, lint, unit smoke and build. Preserve the lockfile and resolve dependency conflicts explicitly. Accessibility tooling and the PDF renderer belong to M8.0 and M11 respectively. [Next.js maintenance policy](https://nextjs.org/support-policy) · [Test strategy](APPLICATION_TEST_STRATEGY.md)
