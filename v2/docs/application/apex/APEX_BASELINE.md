# APEX regression baseline

APEX started at clean `main`, revision `763c98b`. The preceding V2 release and its evidence are frozen. The application-only source recovery artifact is `/private/tmp/voltledger-apex-baseline-763c98b.tar.gz`. Its SHA-256 is `9312a0064553ad93e927c352e80a90c0e924a9833faf1ff9f4eafc2ddffb3764`. Recover the same tracked source at any time with `git archive 763c98b v2/app` in an independent directory. Ignored runtime profiles, identity registries and build output are excluded.

The starting lockfile SHA-256 is `6eef699da3eaebbd9ffbed7e47aa7e7a39e0c71a8a284e248c467759b64768e4`. Node 24.24.0, Next.js 16.5.1, React 19.3.1, TypeScript 6.0.3, Tailwind 4.3.5, mysql2 3.26.6, Recharts 3.11.3, Vitest 5.1.2 and Playwright 1.65.2 define the local implementation. The existing route inventory contains 14 logical pages and five HTTP method/route patterns.

The baseline application uses guarded stored procedures, two scoped runtime identities per app schema, server-side scrypt sessions, SQL-decimal calculations and an isolated browser suite. Its presentation has a simple landing panel, a static workspace navigation, default tables and charts, and no theme or command search. These are product gaps alongside documented local deployment limits.

[Verified previous release](../VOLTLEDGER_FINAL_RELEASE_REPORT.md) · [Baseline database audit](../evidence/apex/database-before.json) · [Previous screenshot index](../evidence/final/screens/manifest.json)
