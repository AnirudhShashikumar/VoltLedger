# Accelerated application mission status

**13 December 2026, Asia/Kolkata.** The administrator provisioned two empty local targets and six scoped localhost logins. The bootstrap ran against the test target first and development second.

| Phase | State and evidence | Next check |
| --- | --- | --- |
| A · Database | Catalog matches the certified replay on both targets. Both admin and consumer logins reproduce 300 fixture records and SHA-256 `449c1384bc8c29ec85a57a6114e5d190e82cd0881f0075fbeea77ba86f744114`. Bootstrap verified identity, server, scope, keys, constraints, original routines and independent Decimal reconciliation. | All 22 exact routine grants and 40 runtime permission denials verified. The saved runtime profiles received MySQL 1045. Operator re-entry is in progress. |
| B · Identity | Local scrypt registry, administrator invitations, activation, opaque sessions and row-bound consumers implemented. | Administrator sign-in and logout verified in production. Unit checks covered expiry and revocation. Consumer activation and cross-owner journeys await runtime authentication. |
| C · Operations | Five application-only routines installed on each isolated schema. Repositories and guarded commands use the original tables and financial routines. | 58 isolated real SQL checks passed. Complete mysql2 service verification. |
| D–F · Portals | Public entry, authentication, dashboard, admin workflows and consumer portal implemented. | Verify actual browser interactions with MySQL. |
| G · Reporting | SQL reports, monthly CSV, bill decomposition and server-side PDF generation implemented. | Compare report values and render authorized PDF output. |
| H–J · Evidence and release | 51 unit tests and three Chromium smoke checks passed. Three public screenshots are reviewed. Handoff and demo material are available. | Capture verified browser states and certify the release after critical tests pass. |

Both isolated application schemas start with 18 consumers, 24 meters, 96 readings, 16 tariff rows, 72 bills, 54 payments and 20 complaints. The fixed reference is 9 December 2026, end of day in Asia/Kolkata. The canonical figures are 14,990.128 kWh, ₹71,812.43 billed, ₹44,104.63 paid, ₹27,707.80 outstanding and 61.4164% collection efficiency. Separate operator action is required for [routine grants and hidden runtime prompts](ACCELERATED_PROVISIONING.md#runtime-activation-after-bootstrap).
