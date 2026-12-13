# M7.1 application workspace and environment setup

**13 December 2026, Asia/Kolkata. M7.1 complete.** VoltLedger V2 has a version-pinned Next.js App Router workspace with strict TypeScript, a minimal Tailwind smoke page, server-only configuration, database target guards, and reproducible verification. Application source is under [v2/app](../../app/). [Setup guide](../../app/README.md) · [Verification evidence](evidence/M7_1_VERIFICATION.json)

## Verified environment and dependencies

| Item | Observed |
| --- | --- |
| Host | macOS **27.2.1** build **26B131**, ARM64, **218 GiB** available at inspection |
| Installed host tools | Node.js 24.14.1 and npm 11.11.0, Git 2.54.0, Python 3.9.6, Xcode clang available |
| Toolchain used | **Node.js 24.24.0 and npm 11.21.3**, darwin-arm64. Used the official distribution in a temporary directory and verified its published SHA-256. System tools were unchanged. [Official checksum](https://nodejs.org/dist/v24.24.0/SHASUMS256.txt) |
| MySQL / local browsers | Homebrew MySQL client **8.4.13**, MySQL Workbench, Google Chrome 158.0.8127.109, and Safari 27.2 available |
| Browser used | Playwright **1.65.2**, official macOS ARM64 Chromium headless shell **159.0.8154.6**, Playwright revision **1255**, installed under the app's local dependencies |
| Git baseline | Clean `main` at `451d4d898e047bcc9c561236bc73429660b216e8` at entry |

| Area | Exact dependency pins |
| --- | --- |
| Framework | Next.js 16.5.1, React 19.3.1, React DOM 19.3.1, react-is 19.3.1 |
| UI and CSS | Tailwind CSS 4.3.5, @tailwindcss/postcss 4.3.5, PostCSS 8.5.23, clsx 2.1.1, tailwind-merge 3.7.3, lucide-react 1.89.0, Recharts 3.11.3 |
| Server and validation | mysql2 3.26.6, Zod 4.6.7, server-only 0.0.1 |
| Types and quality | TypeScript 6.0.3, @types/node 24.19.5, @types/react 19.3.3, @types/react-dom 19.3.0, ESLint 9.39.5, eslint-config-next 16.5.1, Prettier 3.10.2 |
| Tests | Vite 8.4.2, Vitest 5.1.2, @playwright/test 1.65.2 |

The direct requirements match the M7.0 pins for the used framework, database, styling and test packages. shadcn/ui is configured through component metadata, a local badge and class utilities. Additional component generation and identity packages remain at later gates. TypeScript enables strict mode, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, isolated modules and the `@/*` alias. `skipLibCheck` skips third-party declaration checking while project source and generated route contracts are typechecked. [Package manifest](../../app/package.json) · [TypeScript configuration](../../app/tsconfig.json)

The lockfile has **546 resolved package records**, with **441 packages** installed on this host. The initial `npm ci` and an independent offline `npm ci` in a new directory exited 0, and the copied lockfile matched byte for byte. Strict engines and peer resolution were enabled, and `npm ls --all --json` exited 0. Lockfile SHA-256 is `db75539231d2be0521caa8ccae0b79d243c32d16535f2a3e8c5b281439a3a4d3`. Both whole-tree and production npm audits exited 0 with zero direct or transitive advisories reported. ESLint 9 emitted a deprecation notice. The current Next.js import, React and accessibility lint peers exclude ESLint 10, so the tested development pin remains in place. Recheck those plugins before release. npm also reported one optional fsevents install script outside its allowlist. The tested suite passed with that policy in place. [Lockfile](../../app/package-lock.json) · [ESLint version support](https://eslint.org/version-support/) · [npm audit behavior](https://docs.npmjs.com/cli/v11/commands/npm-audit/)

## Implementation and scope

| Location | Created or updated |
| --- | --- |
| `v2/app/` | Package and lockfile, npm/node version controls, TypeScript, ESLint, Prettier, Next.js, Tailwind/PostCSS, Vitest and Playwright configuration, ignored local settings policy and setup guide |
| `src/app/`, `public/` | One static smoke page and layout, CSS tokens and local favicon |
| `src/components/ui/`, `src/lib/` | One shadcn-style badge and browser-safe class utilities |
| `src/server/config/`, `src/instrumentation.ts` | Server-only environment schema, target guard and fail-closed Node startup validation |
| `tests/` | Two pure unit test files, one browser/startup test file and a Vitest-only server-only import fixture |
| `v2/docs/application/` | This report, proposed M7.2 provisioning plan, verification and preservation evidence, and updates to the existing roadmap and decision log |

No product routes beyond the smoke page were introduced. The two portals, authentication and the six proposed app-only routines await their respective approvals. The scaffold has no DB transport or connector calls. Browser configuration is empty; private server configuration is parsed by Zod before the application serves requests. Smoke is the default, with database validation disabled and no mandatory credentials. For enabled validation, development accepts only `voltledger_v2_app_dev` and test only `voltledger_v2_app_test`, with canonical lowercase spelling and valid non-root settings. Automated database tests must select test mode if enabling validation. All six protected schema names are rejected case-insensitively. Empty, malformed, ambiguous, unrecognized and cross-mode targets also fail. Connection identity and grant verification are planned for M7.2.

## Executed checks and acceptance

| Check | Outcome |
| --- | --- |
| `npm run verify` | **Exit 0** on the final workspace |
| Lint, formatting, typecheck | **Exit 0** for each; zero ESLint warnings |
| Vitest | **40 passed** across two test files, with 18 target cases and 22 environment cases |
| Next.js production build | **Exit 0** with Webpack. Generated the static `/` page. Turbopack's CSS worker failed to bind its local socket on this host. |
| Playwright | **3 passed**. Chromium confirmed HTTP 200, styled badge, page rendering, a narrow layout and zero unexpected browser console errors. The third check confirmed production exits 1 for a protected target. |
| Development and production startup | Both separately returned **HTTP 200**. The production process observed **zero outbound socket attempts** during the isolated check. A mixed-case protected target exited **1** with a sanitized message and no outbound attempts. Temporary server ports were closed after verification. |
| Configuration boundaries | In a clean temporary workspace, a deliberate client import of the private module failed to compile as expected. Inspected production HTML and 19 client assets with zero private configuration keys or synthetic secret markers found. Verified Git ignores real local env files. |
| Protected files and databases | Inventoried **327 pre-existing files**. **325** retained their initial bytes, including both ZIPs, migration and seed sources, all screenshots, documents, diagrams and verification scripts. The two approved edits were to the application master plan and decision log. M7.1 opened no MySQL connection, so the live database fingerprint baseline remains the M7.0 evidence. |
| Git and milestone scope | `git diff --check` passed. The Git index stayed clean. Work is confined to the scaffold and application documentation. |

The final startup check includes a regression for a framework behavior observed during verification: a thrown instrumentation error alone left Next.js listening and serving HTTP 500. Invalid configuration now terminates the Node process with exit 1, and the test verifies that exit. The baseline and final hashes are in the [preservation manifest](evidence/M7_1_PROTECTED_FILES.tsv).

## M7.2 approval gate

Approve only isolated development/test provisioning, read-only runtime accounts, explicit authenticated server/schema checks, a guarded app-only bootstrap and read repository integration. The local administrator must create the six localhost identities and grant exact schema privileges through an authorized session. The plan includes the names, grants, safe sequence, verification and preservation checks. Authentication provider and app-only consumer/meter routines remain pending separate approval. [Exact M7.2 provisioning proposal](M7_2_DATABASE_PROVISIONING_PLAN.md)
