# Faculty demonstration and local operation

## Launch

Use the pinned macOS ARM64 Node.js 24.24.0 and npm 11.21.3 from M7.1. The local adapter expects Homebrew MySQL 8.4.13 at `/tmp/mysql.sock`. The dependency tree and Chromium may be installed once before going offline. Use the approved [runtime provisioning instructions](ACCELERATED_PROVISIONING.md) for the private profiles.

```sh
cd /Users/anirudhshashikumar/Documents/Projects/VoltLedger/v2/app
python3 scripts/local.py admin development
npm run build
python3 scripts/local.py start development
```

Create the administrator only once. Use the username you choose and set a new application password at the hidden prompt. It is independent of MySQL credentials. The launcher verifies both runtime identities and prints the local URL, [127.0.0.1:3000](http://127.0.0.1:3000). Stop the server with Ctrl-C. Prepare a verified demo consumer by issuing an invitation for `VL-R4-C001` and activating it through a second browser profile. Use a separate admin and consumer tab context during the demo. For a read-only repeat of the academic dashboard, start with `--snapshot` to use the labelled 9 December 2026 cutoff. For live billing and payments, start without `--snapshot`.

## Six-minute walkthrough

| Elapsed | Demonstration |
| --- | --- |
| 0:00–0:45 | Sign in as administrator. Read the dashboard and explain that the system aggregates actual bills, payments and meter consumption. Show the selected date. |
| 0:45–1:45 | Create consumer `VL-DEMO-CRUD-01` with synthetic contact details. Search by reference, open the detail, update its name, and delete it after confirmation. Demonstrate duplicate rejection with `VL-R4-C001`. Show the existing consumer’s dependency-protected delete response. |
| 1:45–2:50 | Register a new demo meter for consumer ID 1, installed 1 October 2026. Use a unique meter reference per rehearsal. Record 20.000 kWh on 1 October and 145.125 kWh on 1 November. Show the two observations and historical tariff. |
| 2:50–3:45 | Issue the bill for 1 October with issue date 3 November. Show 125.125 kWh, 100 × ₹3.10 and 25.125 × ₹4.65 after per-band rounding, total ₹426.83. |
| 3:45–4:35 | Record a ₹100.00 payment with a unique receipt reference. Open the bill and show ₹326.83 outstanding. |
| 4:35–5:30 | Switch to the consumer. Show the same bill and payment, then file a bill-linked complaint. Switch to admin, resolve it with a note and refresh the consumer’s complaint. |
| 5:30–6:15 | Export an authorized bill or open the report view. Explain the generated closing month, the two same-meter foreign keys, and bill-row locking during payment. Point to the assessed SQL and faculty diagrams. |

## Three-minute fallback

1. Sign in and show the dashboard totals.
2. Perform consumer create, search, update and delete. Demonstrate the duplicate message or the dependent consumer guard.
3. Show a verified posted bill and two boundary observations. Explain the ₹426.83 slab example and partial payment.
4. Switch to the consumer portal. Open the owned bill and show the resolved complaint. Use the saved screenshots if the classroom display fails. Describe any difference between the saved evidence and the live run.

## Safe reset after separate operator authorization

Use a unique meter and receipt reference for rehearsals. Create and delete only the temporary CRUD record. Bills and payments remain traceable. No reset is attached to application startup.

For a certified empty-state rebuild, stop the server. Confirm the requested reset in writing and identify `voltledger_v2_app_dev` as the sole target. Before an administrator clears it, make and verify a private backup of that schema, its procedure grants and the local development identity registry. Confirm the socket, UUID, target and owner independently. The administrator may recreate only the named app development schema when authorized. That action removes its existing application history. Apply the exact development scoped grants, run `python3 v2/app/scripts/bootstrap.py dev --install` from the repository root, reapply only the development statements in the runtime grant script where needed, and run `python3 v2/app/scripts/bootstrap.py dev --runtime-grants` before accepting the reset. Match the certified catalog, 300-row fingerprint and independent financial totals. Recreate or revalidate local identity bindings through the approved activation path before startup. Keep all six certified schemas and the separate test profile outside the reset scope.
