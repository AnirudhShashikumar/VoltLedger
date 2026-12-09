# R4 canonical sample data

The canonical fixture contains **300 fictional records** in the seven approved InnoDB tables. The suggested per-table counts add up to 259, below the requested 300–350 total. The fixture retains 18 consumers, four four-slab schedules and 20 complaints, and spreads the added records across 24 meters, 96 observations, 72 bills and 54 payments. Every table has at least 16 rows. [Faculty notice](../../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [Executed verification](../evidence/R4_SEED_VERIFICATION.md)

## Calendar and scenario design

- Bill opening months are September, October and November 2026. Each meter has the 1 September baseline and the 1 October, 1 November and 1 December boundaries. All meters were installed in August. Meter 24 is retired in the fixture snapshot after its final recorded boundary, and the recorded complete periods remain billable. The inactive profile is the unmetered consumer. Ten consumers have one meter, seven have two, and one has none.
- September contains 0, 50, 100, 150, 200, 250, 300, 350 and 400 kWh observations. It includes 0.005 and 100.010 kWh half-paise cases. Consumption varies across the remaining periods. The same observed boundary can close one bill and open the next.
- Use **9 December 2026, end of day Asia/Kolkata** as the academic reference. Include postings strictly before 9 December 2026 18:30:00 UTC, the next local midnight. A positive remaining balance is overdue when the due date is earlier than 9 December in the local calendar. A payment made on its local due date is on time.
- Six zero-charge bills have no payment rows. Their derived status is PAID. Other bills include single and multiple payments, part settlements and unpaid balances. Some instalments were posted after their due date. Bills store the issued total and the generated closing date. Outstanding balances and payment status are derived.
- Ten complaints are general and ten are bill-linked. A general complaint has a direct consumer ID. A bill complaint resolves its owner through that bill's meter. Eight resolved cases have a valid timestamp and resolution note. The other cases remain OPEN or IN_PROGRESS with NULL resolution fields.
- Names and service addresses are fictional. Email uses `.invalid`, and contact phones use explicit demo tokens. `VL-R5-CRUD-001` is reserved and absent from both loaded schemas.

## Academic tariffs

Every schedule starts at zero. The next lower breakpoint ends the active band, and the final band is open-ended. Rates are synthetic academic examples in INR per kWh.

| Effective date | First 100 kWh | Next 100 | Next 100 | Above 300 | Use |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 September 2026 | 3.00 | 4.50 | 6.00 | 7.50 | Academic baseline |
| 1 October 2026 | 3.10 | 4.65 | 6.20 | 7.75 | October bills |
| 1 November 2026 | 3.20 | 4.80 | 6.40 | 8.00 | November bills |
| 1 January 2027 | 3.35 | 5.00 | 6.55 | 8.20 | Later schedule appended after the 72 existing bills |

Each effective schedule is inserted before its first bill in the fixture. The seed validates it with R3's `assert_tariff_schedule` helper. For the January append, it checks the R3 cutoff against the latest published schedule and every posted bill month, and exports the 72 bill-to-schedule assignments before and after appending the four bands. All 72 assignments matched in rehearsal, test and development. [Historical comparisons](../evidence/R4_HISTORICAL_TARIFF.tsv)

## Reproducibility

The Python generator uses integer milli-kWh, rates in ten-thousandths of a rupee and half-up integer paise per slab. The canonical SQL uses explicit IDs and historical UTC timestamps inside one fixture-owner transaction, with foreign-key and unique checks enabled. The public R3 write procedures commit their own transactions and allocate database IDs. Reading and complaint procedures also record the current UTC time. Direct fixture inserts preserve atomic replay, exact IDs and identical historical timestamps across targets. The read-only R3 schedule validator is called in the transaction. The January cutoff and shared R3 tariff lock are also exercised in the seed. Ordinary writes continue through the R3 guards.

The independent verifier reads committed or in-transaction rows and reprices each bill using Python Decimal and a remaining-usage calculation. It compares the allocation, rate and rounded amount for every slab with MySQL results and compares their sum with the posted bill. It also recomputes all balances and audits integrity on observed rows. [SQL seed](../../database/seeds/001_demo_data.sql) · [Generator](../../database/seeds/generate_demo_data.py) · [Read-only SQL audit](../../database/verification/audit_demo_data.sql) · [Verifier](../../database/seeds/verify_demo_data.py)
