# APEX application handoff

**14 December 2026, Asia/Kolkata.** This directory holds the verified APEX application evidence. The separately owned report workspace was not edited. Keep the certified R0–R9 artifacts for schema, Chen and SQL assessment, the previous V2 evidence for the original release, and these APEX captures for the redesigned application.

| Report area | Evidence to use |
| --- | --- |
| Requirements and architecture | Original seven-table DBMS workflow, a Next.js modular monolith with server-only prepared queries, and optional theme/density display preferences. [Final release and versions](../../apex/APEX_FINAL_RELEASE_REPORT.md) · [CO1–CO5 mapping](../../apex/APEX_ACADEMIC_TRACEABILITY.md) |
| Frontend and integration | [Landing](screens/apex-landing.png), [administrator dashboard](screens/04-admin-dashboard.png), [consumer dashboard](screens/05-consumer-dashboard.png), [activation](screens/02-activation.png), [mobile consumer](screens/apex-consumer-mobile.png) and [dark administrator](screens/apex-admin-dark.png). |
| Actual consumer CRUD | [Create](screens/06-consumer-create.png), [Read](screens/07-consumer-read.png), [Update](screens/08-consumer-update.png), [Delete](screens/09-consumer-delete.png), [duplicate validation](screens/10-duplicate-error.png) and [dependency protection](screens/24-dependent-delete.png). |
| Billing and service | [Reading entry](screens/13-readings.png), [published tariffs](screens/14-tariff.png), [simulator](screens/apex-simulator.png), [bill generation](screens/15-bill-generated.png), [slabs](screens/16-slab-breakdown.png), [payment](screens/17-payment.png), [complaint](screens/18-complaint-filed.png) and [resolution](screens/19-complaint-resolution.png). |
| Analytics and productivity | [Reports](screens/20-reports.png), [attention](screens/apex-attention.png) and [authorized command search](screens/apex-search.png). |
| Documents and test results | [Bill PDF](documents/bill.pdf), [receipt PDF](documents/receipt.pdf), [browser test results](browser-results.json), [SQL integration](mysql-integration.json), [production recovery](production-auth.json) and [screenshot manifest](screens/manifest.json). |

The APEX test bill shows **125.125 kWh** and **₹426.83**, with two nonzero slab charges. Its first ledger payment of ₹100.00 left ₹326.83 due. The canonical R4 cohort at the academic cutoff is a different dataset view. Its verified totals remain 14,990.128 kWh, ₹71,812.43 billed, ₹44,104.63 paid and ₹27,707.80 outstanding. APEX dashboard screenshots show isolated live test activity and must not be used as the source for canonical totals. [Database preservation](database-after.json)

The dashboard, bill and receipt render locally. Account enrolment uses the existing confirmed consumer binding and server identity registry. Aggregate reports export CSV. The release report records deferred options and local deployment limits.
