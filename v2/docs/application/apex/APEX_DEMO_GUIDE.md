# APEX demonstration

## Launch

From `v2/app`, use Node 24.24.0 and the existing ignored local profiles.

```sh
npm run build
python3 scripts/local.py start development
```

Open [the local application](http://127.0.0.1:3000). Use the local development administrator already chosen by the operator. If a classroom identity is absent, use the existing `python3 scripts/local.py admin development` procedure and invite a synthetic consumer through account invitations. Use separate browser contexts to switch roles. Core workflows operate offline. For the fixed academic overview add `--snapshot`; use live mode for demonstrations that post payments.

## Six-minute walkthrough

| Time | Demonstration |
| --- | --- |
| 0:00–0:40 | Show the public landing page and the connected operations workspace. |
| 0:40–1:35 | Create a temporary consumer, locate it through search, edit it, delete it, and compare the dependency-protected example. |
| 1:35–2:35 | Show an installed meter and its reading timeline. Open eligibility for the paired October observations. |
| 2:35–3:35 | Simulate 125.125 kWh on the October 2026 schedule. Compare ₹426.83 with the issued bill and its slab rows. |
| 3:35–4:25 | Record ₹100.00 against the eligible demo bill and show the ₹326.83 balance and receipt. |
| 4:25–5:25 | Change to the consumer. Show owned bill and meter history, download the bill and create a complaint from the bill. |
| 5:25–6:00 | Resolve the complaint, show the browser outcome and explain the scoped MySQL procedure and exact slab math. |

## Three-minute fallback

Show the landing and both dashboards. Demonstrate consumer create, search, edit and delete. Open a prepared ₹426.83 bill and its slab breakdown, then switch roles and show the owned receipt and resolved complaint.

## Extended showcase

Filter the dashboard by October 2026. Compare billed and collected monthly values in reports and export their CSV. Use the command palette to find the demo meter, switch appearance, and open the attention centre. Show the two role scopes and the bounded export.

## Safe rehearsal

Use the isolated application test target for browser tests. Repeat the existing development rehearsal with a new synthetic meter and receipt reference per pass. Never reset or repurpose any certified database. The [existing safe reset and credential setup](../ACCELERATED_DEMO.md) remains the operator procedure.

If your existing local process occupies port 3000, start APEX with `python3 scripts/local.py start development --port 4342` and use [the alternate local URL](http://127.0.0.1:4342). Leave the existing process running.

For the worked billing scenario, use a synthetic meter installed on 1 October 2026 under the verified demo consumer. Record 20.000 kWh on 1 October and 145.125 kWh on 1 November, then issue the October bill with a 3 November issue date. The October schedule charges ₹310.00 for the first 100 kWh and ₹116.83 for the next 25.125 kWh.
