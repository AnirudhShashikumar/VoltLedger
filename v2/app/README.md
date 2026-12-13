# VoltLedger V2

VoltLedger is an academic electricity bill management system. Next.js renders the administration and consumer portals. Server-side mysql2 code connects to the certified seven-table, 42-column MySQL model in two isolated application schemas.

## Local setup

Use macOS ARM64 with Node.js **24.24.0**, npm **11.21.3** and MySQL **8.4.13**. Install pinned dependencies and the application-local Chromium once before going offline.

```sh
npm ci
npm run browser:install
npm run verify
```

Use the [operator provisioning instructions](../docs/application/ACCELERATED_PROVISIONING.md) for schema and runtime accounts. When provisioned, run `python3 scripts/local.py configure development` and `python3 scripts/local.py configure test` from this directory. Passwords go into hidden local prompts and owner-only ignored profiles. A profile is saved after both matching MySQL runtime identities authenticate. The test mode accepts only `voltledger_v2_app_test`.

Create the first development administrator with `python3 scripts/local.py admin development`. Then start the built app with `python3 scripts/local.py start development` or run the development server with `python3 scripts/local.py dev development`. Both launchers listen on [127.0.0.1:3000](http://127.0.0.1:3000). To use the fixed canonical cutoff for a dashboard presentation, add `--snapshot`. Read the [demonstration guide](../docs/application/ACCELERATED_DEMO.md) for setup, workflow and reset.

| Command                                                        | Purpose                                                                                  |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `npm run verify`                                               | Lint, formatting, typecheck, unit tests, production build and smoke browser verification |
| `python3 scripts/local.py check development --snapshot`        | Verify both development runtime accounts and the canonical financial snapshot            |
| `python3 scripts/local.py check test`                          | Verify both test runtime accounts and scoped queries                                     |
| `PYTHONDONTWRITEBYTECODE=1 python3 tests/integration/mysql.py` | Run 58 isolated SQL integration checks using existing test login paths                   |
| `python3 scripts/local.py e2e test`                            | Start the built app against isolated MySQL and run the ten Playwright browser journeys   |

Use `--snapshot` for the test profile reconciliation before mutating integration tests. The SQL and browser suites leave synthetic additions in the isolated test schema. Their generated references make runs independent. Reports in development start with the certified 300 records.

The production and development builds use Webpack. The locked macOS ARM64 install includes native dependencies. Avoid Rosetta and install the browser again after replacing `node_modules`. [Next.js CLI](https://nextjs.org/docs/app/api-reference/cli/next) · [Playwright browsers](https://playwright.dev/docs/browsers)

## Code map

- `src/app` holds public pages, protected workspace pages, server actions and Route Handlers.
- `src/server/auth` owns the scrypt registry, invited enrollment and opaque sessions.
- `src/server/db` owns the scoped mysql2 pools and per-checkout server checks.
- `src/server/operations` holds parameterized SQL, command validation, guarded routine calls, reports and PDF rendering.
- `database` and `scripts/bootstrap.py` contain app-only migrations, scoped runtime grants and the certified bootstrap assembly.
- `tests/unit`, `tests/integration`, `tests/e2e` and `tests/browser-db` contain tests with distinct target requirements.

[API and page inventory](../docs/application/ACCELERATED_INVENTORY.md) · [Security model](../docs/application/ACCELERATED_SECURITY.md) · [Application evidence](../docs/application/evidence/final/REPORT_APPLICATION_HANDOFF.md)
