# D4 synthetic sample data

The portable seed represents a fictional Bengaluru electricity service cohort. Eighteen commissioned meters belong to 15 of 18 profiles. Three profiles have two meters each. The remaining profiles show pending enrollment, an administrator-filed pre-enrollment enquiry, and unused-profile deactivation. There are two administrator accounts and 15 redeemed consumer accounts. The 18 invitations include 15 redeemed, one revoked, one expired and one pending as of the evaluation instant.

All names, business references and situations are fixture data. The locality names provide context in complaint descriptions without creating new schema fields. Contact phones are NULL and emails use `voltledger.example.invalid`. The account verifier is an unusable fixture marker and the pending invitation verifier is a synthetic digest. The historical rows support database demos and do not supply login credentials.

## Calendar and tariffs

| Billed period | Opening and closing observations | Bill issue and due dates | Payment dates |
| --- | --- | --- | --- |
| October 2026 | 1 October commissioning baseline and 31 October closing | Issued 2 November, due 17 November | 2–30 November |
| November 2026 | Reused 31 October closing and 30 November closing | Issued 2 December, due 17 December | 3–5 December |

Cutoff for instructor demos is **6 December 2026 at noon Asia/Kolkata** (`06:30 UTC`). Complaint histories open between 8 November and 5 December. Historical event instants are stored in UTC. Reading slots, billing periods, issue and due dates use the Asia/Kolkata calendar. One October closing was accepted on 1 November with an audit reason and was available before billing.

Both tariff versions are academic fixtures. V1 was published on 24 September and starts on 1 October. V2 was published on 24 October and starts on 1 November. Effective dates select the historical rate for the billed month independently of when the bill was issued.

| Version | Fixed charge (INR) | 0–100 kWh | 100–200 kWh | 200–300 kWh | 300 kWh and up |
| --- | ---: | ---: | ---: | ---: | ---: |
| `TV-D4-OCT` | 100.00 | 3.00 | 4.50 | 6.00 | 7.50 |
| `TV-D4-NOV` | 110.00 | 3.20 | 4.80 | 6.20 | 7.80 |

Unit rates are INR per kWh. Bands are contiguous, lower-inclusive and upper-exclusive. Each version has one open final band. The two configuration relations contain two schedules and eight bands because those are the rate definitions needed by two complete billing periods. Every other relation has at least 15 rows.

## D5 and D6 handoff

| Task | Verified fixture evidence |
| --- | --- |
| Q01–Q03 | `CV-D5-CRUD` is reserved and absent. Create it for the disposable operation sequence and confirm its absence after deletion. |
| Q04 | `CV-D4-001` owns two meters with bills under both rates. `B-D4-001` shows October 350 kWh and INR 1,825.00. |
| Q05 | 16 fully paid bills, 12 partially paid and eight unpaid. Four bills have multiple postings. Nine positive balances are overdue and 11 are within term. |
| Q06 | The 18 November meter-months average 250.125 kWh. Seven are above, one equals the average and ten are below. |
| Q07 | Nine unresolved cases across all three paths correspond to eight distinct consumers. A case reopened by its owner contributes to this result. |
| Q08 | Five November consumer totals are above 300 kWh. Two meters contribute to `CV-D4-001` at 340.000 kWh. `CV-D4-002` is exactly 300.000 kWh and falls outside the strict threshold. |
| D6 | 32 real fixture postings are distributed over November and December with selective local-date windows. Measure the optimizer on an isolated copy, following the planned scale-up if the small dataset does not select the index. |

The audit fixture uses codes for approved business actions such as `PUBLISH_TARIFF`, `ISSUE_BILL`, `POST_PAYMENT` and `REOPEN_COMPLAINT`. These represent the corresponding actions in the business rules and do not establish an application-wide code registry. Complaint events record the complete history, including resolutions, visibility and terminal closure. [Business rules](../planning/BUSINESS_RULES.md) · [Execution evidence](../evidence/database/D4_SEED_VERIFICATION.md)

## Seed and replay

The generated SQL is standalone. It selects no database and loads rows in dependency order within one InnoDB transaction. Select an approved **empty** migrated schema and use a client configured to stop on the first error. D9 can incorporate this file after its schema setup, with the transaction boundaries retained. Existing persistent rows are outside the seed's reset policy. The D4 loader rejects nonempty test or development targets. A later administrative reset requires its own isolation and authorization.

```sh
python3 database/seeds/generate_demo_data.py --check
python3 database/verification/verify_seed_data.py verify
mysql --login-path=voltledger-d2-test --database=voltledger_test --batch \
  < database/verification/verify_seed_data.sql
```

Omit `--check` to rebuild the seed from its deterministic source. The loader's `load-test` and `load-dev` commands are for fresh D2 targets. The D2 rollback constraint suite also requires an empty test schema. [Seed SQL](../../database/seeds/001_demo_data.sql) · [Generator](../../database/seeds/generate_demo_data.py) · [Loader and independent verifier](../../database/verification/verify_seed_data.py)
