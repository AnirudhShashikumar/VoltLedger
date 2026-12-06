# Intermediate SQL assessment plan

Exactly eight **deadline** queries are assessed. Their Q01–Q08 IDs are local to this submission. The broader [M12 portfolio](PROJECT_MASTER_PLAN.md#sql-portfolio) retains its own identifiers. D5 executed the eight canonical statements twice in test and twice in development. D7 will capture the matching Workbench outputs. [SQL portfolio](../database/ASSESSED_SQL_QUERIES.md) · [Actual results](../evidence/database/D5_QUERY_EXECUTION_RESULTS.md) · [D7 manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md)

Use the [approved schema](../database/RELATIONAL_SCHEMA.md), [billing rules](../database/BILLING_SPECIFICATION.md) and the [D4 fixture](DEADLINE_SUBMISSION_PLAN.md#d4-deterministic-sample-targets). Use a fixed cohort and sort order and record them in the evidence manifest. Q01–Q03 run sequentially on one confirmed-unused synthetic profile. Their verification SELECTs form part of the same numbered demos.

| Deadline ID | Assessed statement and grain | Approved paths and restrictions | Expected verification or output | Screenshot filename |
| --- | --- | --- | --- | --- |
| Q01 | INSERT one disposable consumer | Use a stable new synthetic consumer_ref, e.g. CV-D5-CRUD, nonempty synthetic display name and allowed defaults. No account, invite, meter or case. | Workbench action reports one inserted row. Verification SELECT returns exactly the newly inserted reference, intended name and default state. | Q01_INSERT.png |
| Q02 | UPDATE the same consumer's contact information | Change the fictional contact number using the exact reference and generated PK from Q01. Preserve identity, name and state. | Action reports one changed row. The result displays original and replacement phone numbers. | Q02_UPDATE.png |
| Q03 | DELETE that eligible unused consumer | Precheck absence of account/invite/meter/case, then delete that exact demo row only. A referenced-record negative test belongs outside the assessed successful sequence. | Action reports one deleted row. Verification SELECT yields a labelled count of zero for the ref. Baseline count is restored. | Q03_DELETE.png |
| Q04 | INNER JOIN retrieving consumer bills with meter and tariff | Join the consumer and tariff paths and both pinned reading roles. Keep one row per issued bill. | 36 rows cover both tariffs. The 350 kWh October bill totals ₹1,825. | Q04_JOIN_BILLING.png |
| Q05 | JOIN outstanding bills and payment summary | Group successful payments by bill before a LEFT JOIN to bills. Use zero when no payment exists. Compare posted total less paid total to zero. Flag overdue only for positive balance after due date as of 6 December 2026. | Shows zero-paid and partly-paid balances without duplicating rows. Excludes fully-paid bills. Overdue and not-yet-due examples both remain distinguishable. | Q05_JOIN_OUTSTANDING.png |
| Q06 | Scalar subquery for above-average electricity consumption | Define usage per issued meter-month as closing less opening via the two pinned references. Compare November readings against the average of the same bill cohort. Use strict greater-than. | Results above the verified average appear once per bill. Equal/below cases are excluded. Establish a nonempty qualifying subset with D4. | Q06_SUBQUERY_CONSUMPTION.png |
| Q07 | Correlated subquery for consumers with unresolved complaints | Resolve the case subject through exactly one approved path: general_consumer_id, owned meter, or bill's meter. Inside EXISTS, select the latest event by event_seq. OPEN or IN_PROGRESS is unresolved. | At most one row per consumer. Closed/resolved cases alone do not qualify. A reopened case qualifies from its latest event. Test all three context branches. | Q07_SUBQUERY_COMPLAINTS.png |
| Q08 | Aggregate consumption report with GROUP BY and HAVING | At consumer/month grain, SUM exact usage once per issued bill and COUNT meters/bills as explicitly labelled. Use a fixed declared threshold, initially greater than 300 kWh for November. | Show a qualifying consumer with multiple meters and excluded low or equal totals. Confirm independently using pinned readings, without multiplying by payment or charge-line rows. | Q08_GROUP_BY_HAVING.png |

Set Q04–Q08 to stable order with a unique tie-breaker. Keep actual displayed dates and query thresholds with the captured results. Change a planning filter only if required for a meaningful test, and record the chosen values in the final script and manifest.

## Mandatory SQL coverage

| Faculty criterion | Primary evidence |
| --- | --- |
| 6–8 assessed queries, each with output | Exactly eight, Q01–Q08. D7 captures each. |
| INSERT, UPDATE and DELETE | Q01, Q02 and Q03 in a rollback transaction, with supporting verification grids. |
| At least two JOIN queries | Q04 explicit INNER JOIN paths; Q05 LEFT JOIN to grouped payments. |
| At least two subqueries | Q06 scalar AVG subquery; Q07 correlated EXISTS using latest status. |
| Aggregate functions with GROUP BY and HAVING | Q08 includes SUM and HAVING. Q05 further demonstrates grouped payment aggregation. |
| Index and real EXPLAIN evidence | Supplement O01 under D6, separately numbered. |

## Supplementary numbering

- **O01** records matched plans, test index creation and unchanged results for the collections report. D6 preserved traditional EXPLAIN, JSON and actual iterator output. D7 captures four supplementary screenshots in the [manifest](../evidence/database/D7_QUERY_CAPTURE_MANIFEST.md#o01-supplementary-captures).
- **X01** bill procedure with checked rounds and lines, **X02** successful-payment immutability trigger with its isolated rejection, **X03** committed mutation, **X04** rollback and unchanged postcondition. Each requires execution and proof if included. X02 contains an expected rejection and stays outside the main success-only run unless explicitly handled.
- Keep referential, boundary and rollback probes separated from the eight assessed identifiers. No supplementary captures count toward the eight.
