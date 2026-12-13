# Application pages and API inventory

The App Router has seven Next route patterns that resolve to fourteen public or protected logical pages. Query-based detail states share their parent page and the same authorization. Framework fallback and loading/error states are excluded from the page count.

| Logical page or family | Routes | Authorized audience |
| --- | --- | --- |
| Entry, login, activation | `/`, `/login`, `/activate` | Public |
| Dashboard | `/workspace` | Both roles, with different scope and actions |
| Consumer records and CRUD | `/workspace/consumers` | Administrator |
| Meter records and history | `/workspace/meters` | Administrator or owner |
| Monthly observations | `/workspace/readings` | Administrator or owner |
| Published schedules | `/workspace/tariffs` | Administrator |
| Billing and slab details | `/workspace/bills` | Administrator or owner |
| Payment ledger and receipts | `/workspace/payments` | Administrator or owner |
| Complaints | `/workspace/complaints` | Administrator or owner |
| Profile | `/workspace/profile` | Owner |
| Invitations | `/workspace/enrollment` | Administrator |
| Analytics | `/workspace/reports` | Administrator |

The four Route Handler files expose five method-and-route patterns. At the fixed allowlist level these cover 23 operations: one health read, eight ledger reads, eleven guarded ledger writes, one monthly CSV and two PDF downloads. Authentication, account invitation, activation, sign-out and browser forms use server actions. The dashboard is a server-rendered aggregate. This consolidates the earlier [draft API contracts](API_CONTRACTS.md).

| HTTP route | Operations |
| --- | --- |
| `GET /api/health` | Minimal readiness check against the allowed MySQL runtime. |
| `GET /api/ledger/{area}` | Consumers, meters, readings, tariffs, bills, payments, complaints and profile. Paged and scoped where applicable. |
| `POST /api/ledger/{command}` | Consumer create, update and delete; meter register and retire; reading record/correct; tariff publish; bill issue; payment post; complaint file and transition. |
| `GET /api/reports?first=YYYY-MM&last=YYYY-MM` | Administrator monthly CSV report. |
| `GET /api/download/{bills\|payments}/{id}` | Authorized bill PDF or receipt PDF. |

[Page sources](../../app/src/app) · [Server operations](../../app/src/server/operations)
