# VoltLedger test strategy

This catalog contains **43 planned implementation cases** and five separate review gates. The [M1 acceptance cases](REQUIREMENTS_ACCEPTANCE_CASES.md) group domain and quality acceptance scenarios and reference these implementation case IDs. Implementation cases remain unexecuted. Use fixed fixture dates and predictable values, and assert authoritative database state after each operation. Add cases when approved scope or an observed regression justifies them.

## Execution and test data

| Layer | Planned harness and setup | Evidence target |
| --- | --- | --- |
| Database | Run versioned integrity scripts on isolated MySQL with the test identity. Seed a small exact fixture for correctness and a separate 12-month dataset for reports. Use independent pooled connections for concurrency. | `docs/evidence/testing/sql-results.md`, `docs/evidence/sql/constraints.txt`, `billing.txt`, `seed-reconciliation.txt`. |
| Unit | Vitest for request validation, session expiry behavior, and application-domain result shaping. Keep the manual calculation oracle separate from the SQL implementation. | `docs/evidence/testing/verification.md`. |
| Integration | Run route/service tests against the dedicated test schema. Verify persisted fields, error mapping, role and owner checks, and read-only reports. | `docs/evidence/testing/verification.md`, `security-results.md`. |
| System | Playwright with synthetic admin and consumer sessions, and one keyboard/mobile pass. Verify persistent state via UI reload and approved SQL evidence. | `docs/evidence/testing/verification.md`, screen captures under `docs/evidence/application/`. |

Fixture examples use a valid meter and an authenticated administrator, two different billed consumers, two versioned tariffs and independently calculated bill expectations. Keep reset scripts limited to the isolated test schema. For overlapping bill/payment requests, put each transaction on its own connection, assert lock and commit ordering where relevant, and verify final balance and row counts after both finish. For rollback, induce a controlled failure after an intermediate write and inspect effects from a fresh connection.

## Database cases

| ID | Setup or operation | Expected result |
| --- | --- | --- |
| DB01 | Valid 1250→1600 kWh endpoints and sample four-band tariff. | Consume 350 kWh. Energy ₹1,725 plus fixed ₹100 equals ₹1,825 with matching lines. |
| DB02 | Use identical cumulative values in consecutive slots. | Zero consumption is valid. The illustrative fixed charge is ₹100. |
| DB03 | Bill exactly 100, 200 and 300 kWh and just above each boundary. | Only eligible bands are charged, with no skipped or duplicated units. |
| DB04 | Bill 100.001 kWh and a fixture producing a half-paise line charge. | Exact units and M1 line rounding. A raw ₹0.005 line posts ₹0.01, while the second-band charge at 100.001 kWh posts ₹0.00. |
| DB05 | Submit a negative or lower cumulative reading. | Rejected with no persisted row. |
| DB06 | Insert the same meter and reading slot twice. | One reading and a duplicate result. |
| DB07 | Try missing endpoints, endpoints on different meters or a disallowed period. | No bill or partial writes. |
| DB08 | Attempt a backfill that breaks neighbouring readings or changes a posted bill. | Both chronological neighbours are respected. Reads pinned by issuance and resulting bills stay unchanged. |
| DB09 | Replace a meter or submit a correction to a baseline fixture. | Replacement occurs at a month boundary with final closing and new baseline. No cross-meter consumption delta. |
| DB10 | Publish a slab gap, overlapping band or invalid terminal range/rate. | Publication rejected and prior tariff remains usable. |
| DB11 | Publish overlapping effective ranges and test exact adjacent boundary. | Overlap fails. Beginning on the effective local month, the billed month selects one version. |
| DB12 | Introduce a new tariff version after a bill is issued. | Old version and amount remain reproducible. New bills use applicable version. |
| DB13 | Attempt sequential duplicate bill generation for the same approved period. | One bill and one set of charge lines. |
| DB14 | Generate the same bill from independent concurrent sessions. | One committed bill; second request resolves to duplicate or existing bill per contract. |
| DB15 | Post a valid partial payment and then the remainder. | Accurate partial and zero final balances and two receipt records. |
| DB16 | Fail after intermediate billing/payment write. | Transaction rollback restores all affected facts and audit/history as applicable. |
| DB17 | Submit zero, negative or excessive payment and competing payments exceeding balance. | Invalid amounts rejected. Concurrent postings never exceed the billed amount. |
| DB18 | Retry an already posted payment with identical and conflicting payloads. | One posting and original receipt on equivalent retry; conflict for differing content under the same actor/token. |
| DB19 | Try unknown FK, required NULL and deletion with dependent data. | Invalid writes and referenced deletion fail. No orphans. |
| DB20 | Allow one complaint transition and attempt a prohibited transition or missing required note. | Valid state has one history event; rejected attempt leaves state and history unchanged. |

## Unit and integration cases

| ID | Setup or operation | Expected result |
| --- | --- | --- |
| UT01 | Validate valid decimal and disallowed precision, missing amount or out-of-range numeric input. | Exact representation reaches SQL; invalid values fail validation. |
| UT02 | Submit malformed date and invalid enum or pagination requests. | Clear field-level validation and bounded pagination. |
| UT03 | Evaluate session expiry at, before and after the boundary. | Authentication only within the allowed validity interval. |
| UT04 | Exercise domain-error mapping for duplicate, FK and connection failure. | User-safe response with appropriate error class. |
| UT05 | Validate sort/filter mapping and decimal serialization. | Allowlisted SQL structure and exact output values for money and consumption. |
| IT01 | Invite-based enrollment, admin provisioned login, invalid credentials, and logout replay. | Correct session lifecycle, generic login failure and revoked access. |
| IT02 | Submit valid and invalid profile, meter and reading forms through normal server entry points. | Valid write survives reload; invalid operations leave DB unchanged. |
| IT03 | Admin generates bill from readings; consumer requests its detail and pays partly. | DB-backed bill, exact lines, updated outstanding and corresponding receipt. |
| IT04 | Compare revenue, outstanding, consumption and complaint summary to manual fixtures including no-payment and multi-payment bills. | Correct aggregation without fan-out, correct boundaries and clear empty results. |
| IT05 | Consumer attempts admin-only create, update and delete paths. | Server denies access and no state changes follow. |
| IT06 | A second consumer requests another consumer’s meter, bill, receipt, complaint or download. | Owner scope is enforced for each entry point. |
| IT07 | Through admin endpoints delete an eligible record and attempt dependent deletion. | Eligible row genuinely disappears. Protected row stays and user sees a safe error. |
| IT08 | Verify SQL value binding with benign SQL-like punctuation and sorting/filter tests. | Input stays data. Query structure stays allowlisted. |
| IT09 | Start a request with simulated DB unavailability and verify response and server logs. | Safe message plus diagnosable connection failure without leaking secrets. |
| IT10 | Attempt state change without a valid session or approved same-site anti-CSRF protection. | No write persists. |
| IT11 | Submit complaint, apply allowed admin status, and fetch as consumer. | Correct history order and visibility, with administrative-only fields excluded. |

## Browser cases

| ID | Setup or operation | Expected result |
| --- | --- | --- |
| UI01 | Navigate at desktop and mobile widths, keyboard-only as applicable. | Role navigation, form labels, focus, tables and chart alternatives are usable. |
| UI02 | Create, browse, edit and reload an unreferenced admin record and test empty search. | Real DB changes survive refresh. A missing query shows an actionable empty state. |
| UI03 | Confirm DELETE on the disposable record and attempt DELETE on a referenced record. | Successful and rejected operations are evidenced separately. |
| UI04 | Consumer views bill, simulates a partial payment, then submits a complaint; admin resolves it. | The bill balance, receipt and complaint history match database state. |
| UI05 | Check expired session, consumer URL ownership and download boundary. | Protected data stays inaccessible and recovery feedback is clear. |
| UI06 | Open admin analytics with normal and empty filters and retrieve an authorized bill download. | Totals reconcile, empty UI is clear, and bill line text matches stored facts. |
| UI07 | Trigger a duplicate or invalid form entry, then correct it and resubmit. | Error is descriptive and accessible; correction succeeds without duplicate side effects. |

## Review and release gates

M2 executed the RV-02 conceptual review. The [scenario walkthrough](../database/CONCEPTUAL_MODEL_VALIDATION.md) and [Chen exports](../database/ER_DIAGRAM_GUIDE.md) record the scope and evidence. M3 completed RV-03 as a logical assessment with a [32-scenario relational walkthrough](../database/RELATIONAL_MODEL_VALIDATION.md) and an [FD assessment](../database/FUNCTIONAL_DEPENDENCIES.md). The cases linked from those reviews remain pending database/application execution.

| ID | Verification | Acceptance |
| --- | --- | --- |
| RV-01 | Cross-check faculty report checklist, render every page, inspect front matter and update TOC. | Exact template rules met or faculty-approved variance recorded. |
| RV-02 | Inspect Chen ER against M1 workflows. | Keys, entities, relationships, participation and cardinalities complete in standard notation. |
| RV-03 | Review logical diagram, FDs, sample decomposition and all relation definitions. | At least six related tables through 3NF with real PK/FK and justified historical facts. |
| RV-04 | Compare meaningful SQL results and recorded plans in M12. | Report mix, edge cases and actual `EXPLAIN` data are reproducible. |
| RV-05 | Review grants, settings, data isolation and release artifacts. | Distinct non-root least-privilege roles; evidence and repository free of secrets. |

Record for each run the test ID, dataset and seed, MySQL and application versions, command, expected and actual result, outcome, evidence location, and issue if applicable. Use Pending, Passed, Failed or Blocked after identifying execution state. Re-run affected cases after fixes and run the agreed suite before release. The report should map evidence to its unit, system/integration and edge-case tables. Report fixture limitations and measured performance separately from planned targets.
