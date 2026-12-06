# Intermediate SQL assessment plan

Exactly eight **deadline** queries are assessed in D5. Their Q01–Q08 IDs are local to this submission. The broader [M12 portfolio](PROJECT_MASTER_PLAN.md#sql-portfolio) retains its own identifiers. D0 specifies purpose and verification. No SQL has been authored or run for this deadline packet.

Use the [approved schema](../database/RELATIONAL_SCHEMA.md), [billing rules](../database/BILLING_SPECIFICATION.md) and the [D4 fixture](DEADLINE_SUBMISSION_PLAN.md#d4-deterministic-sample-targets). Use a fixed cohort and sort order and record them in the evidence manifest. Q01–Q03 run sequentially on one confirmed-unused synthetic profile. Their verification SELECTs form part of the same numbered demos.

| Deadline ID | Assessed statement and grain | Approved paths and restrictions | Expected verification or output | Screenshot filename |
| --- | --- | --- | --- | --- |
| Q01 | INSERT one disposable consumer | Use a stable new synthetic consumer_ref, e.g. CV-D5-CRUD, nonempty synthetic display name and allowed defaults. No account, invite, meter or case. | Workbench action reports one inserted row. Verification SELECT returns exactly the newly inserted reference, intended name and default state. | Q01_Insert_Consumer.png |
| Q02 | UPDATE the same consumer | Change one permitted display field using the exact unique reference from Q01. Leave identity and state intact. | Action reports one changed row. Verification SELECT shows new field and unchanged identity, checked against Q01. | Q02_Update_Consumer.png |
| Q03 | DELETE that eligible unused consumer | Precheck absence of account/invite/meter/case, then delete that exact demo row only. A referenced-record negative test belongs outside the assessed successful sequence. | Action reports one deleted row. Verification SELECT yields a labelled count of zero for the ref. Baseline count is restored. | Q03_Delete_Unused_Consumer.png |
| Q04 | INNER JOIN retrieving consumer bills with meter and tariff | Follow bills → meters → consumers and bills → tariff_versions. Keep one row per issued bill and show bill month, serial, consumer ref, version and posted amount. | Historical and new tariff rows link to their correct version. The illustrative 350 kWh October bill totals ₹1,825 if the planned V1 fixture is used. | Q04_Consumer_Bills_Meter_Tariff.png |
| Q05 | JOIN outstanding bills and payment summary | Group successful payments by bill before a LEFT JOIN to bills. Use zero when no payment exists. Compare posted total less paid total to zero. Flag overdue only for positive balance after due date as of 6 December 2026. | Shows zero-paid and partly-paid balances without duplicating rows. Excludes fully-paid bills. Overdue and not-yet-due examples both remain distinguishable. | Q05_Outstanding_Bills.png |
| Q06 | Scalar subquery for above-average electricity consumption | Define usage per issued meter-month as closing less opening via the two pinned references. Compare November readings against the average of the same bill cohort. Use strict greater-than. | Results above the verified average appear once per bill. Equal/below cases are excluded. Establish a nonempty qualifying subset with D4. | Q06_Above_Average_Consumption.png |
| Q07 | Correlated subquery for consumers with unresolved complaints | Resolve the case subject through exactly one approved path: general_consumer_id, owned meter, or bill's meter. Inside EXISTS, select the latest event by event_seq. OPEN or IN_PROGRESS is unresolved. | At most one row per consumer. Closed/resolved cases alone do not qualify. A reopened case qualifies from its latest event. Test all three context branches. | Q07_Unresolved_Complaints.png |
| Q08 | Aggregate consumption report with GROUP BY and HAVING | At consumer/month grain, SUM exact usage once per issued bill and COUNT meters/bills as explicitly labelled. Use a fixed declared threshold, initially greater than 300 kWh for November. | Show a qualifying consumer with multiple meters and excluded low or equal totals. Confirm independently using pinned readings, without multiplying by payment or charge-line rows. | Q08_High_Consumption_Report.png |

Set Q04–Q08 to stable order with a unique tie-breaker. Keep actual displayed dates and query thresholds with the captured results. Change a planning filter only if required for a meaningful test, and record the chosen values in the final script and manifest.

## Mandatory SQL coverage

| Faculty criterion | Primary evidence |
| --- | --- |
| 6–8 assessed queries, each with output | Exactly eight, Q01–Q08. D7 captures each. |
| INSERT, UPDATE and DELETE | Q01, Q02 and Q03, respectively, with one verification SELECT per demo. |
| At least two JOIN queries | Q04 explicit INNER JOIN paths; Q05 LEFT JOIN to grouped payments. |
| At least two subqueries | Q06 scalar AVG subquery; Q07 correlated EXISTS using latest status. |
| Aggregate functions with GROUP BY and HAVING | Q08 includes SUM and HAVING. Q05 further demonstrates grouped payment aggregation. |
| Index and real EXPLAIN evidence | Supplement O01 under D6, separately numbered. |

## Supplementary numbering

- **O01a/O01b** compare baseline and chosen index plans for the same read query. **O01c** may show EXPLAIN ANALYZE with actual iterator metrics.
- **X01** bill procedure with checked rounds and lines, **X02** successful-payment immutability trigger with its isolated rejection, **X03** committed mutation, **X04** rollback and unchanged postcondition. Each requires execution and proof if included. X02 contains an expected rejection and stays outside the main success-only run unless explicitly handled.
- Keep referential, boundary and rollback probes separated from the eight assessed identifiers. No supplementary captures count toward the eight.
