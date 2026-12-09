# R5 assessed SQL queries

The portfolio runs on the seven-table VoltLedger V2 schema and its approved R4 fixture. It covers the faculty DML, join, subquery and aggregation requirements. Run Q01–Q03 in order in one fresh V2 owner connection and let Q03 roll it back. Q04–Q08 are suitable for a runtime connection. The full-bundle SQL is the exact concatenation of the individual modules. The verified runner uses the owner for the first three modules, then the runtime account for the remaining five in a read-only transaction. [Faculty notice](../../../docs/references/FACULTY_INTERMEDIATE_SUBMISSION_NOTICE.md) · [Assessed bundle](../../database/queries/assessed_queries.sql) · [Executed results](../evidence/R5_QUERY_EXECUTION_RESULTS.md)

The analytical reference is 9 December 2026 end of day in Asia/Kolkata. For UTC-stored payment timestamps, the exclusive cutoff is 9 December 2026 at 18:30:00 UTC. Use a fresh strict session with `ONLY_FULL_GROUP_BY`, foreign-key checks and unique checks enabled. The verified runner uses UTC and a session division precision increment of four, which gives the displayed seven-decimal November mean.


## Q01 Consumer registration

| Item | Explanation |
| --- | --- |
| Business objective | Register one disposable consumer with synthetic contact details. |
| SQL concept | INSERT, schema defaults, a verification SELECT and immediate ROW_COUNT capture. |
| Logic | The first SELECT counts the reserved reference. The INSERT supplies the mandatory contact fields and omits status, so the schema supplies ACTIVE. The first SET preserves the affected-row count and the next SET saves the inserted ID. |
| Expected result | The initial count is zero. One row is inserted and its status is ACTIVE. |
| Actual result | All four runs showed zero before insertion, one inserted row and ACTIVE. |
| Correctness | The unique consumer reference rejects duplicates. The next statement after the mutation records ROW_COUNT. Keep the transaction open for Q02. |
| Viva | A DEFAULT supplies a value when the INSERT leaves that column out. |

[Exact SQL module](../../database/queries/Q01_INSERT.sql)

```sql
-- Q01 INSERT. Run Q01, Q02 and Q03 in order in a fresh V2 owner session with stop-on-error.
START TRANSACTION;
SET @r5_demo_id := NULL, @r5_updated_rows := NULL;

SELECT COUNT(*) AS existing_demo_consumers
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

INSERT INTO consumer (consumer_ref, full_name, contact_phone, contact_email, postal_address)
VALUES ('VL-R5-CRUD-001', 'R5 Workshop Desk', 'DEMO-R5-0100',
        'demo-r5@voltledger.example.invalid', 'Assessed SQL Demo Ward, Bengaluru');
SET @r5_inserted_rows := ROW_COUNT();
SET @r5_demo_id := IF(@r5_inserted_rows = 1, LAST_INSERT_ID(), NULL);

SELECT @r5_inserted_rows AS inserted_rows, c.consumer_id, c.consumer_ref,
       c.full_name AS consumer_name, c.contact_phone, c.status
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;
```

## Q02 Change the contact number

| Item | Explanation |
| --- | --- |
| Business objective | Update the primary contact number of the consumer just registered. |
| SQL concept | Keyed UPDATE, verification SELECTs and affected rows. |
| Logic | Show the old contact value, assign the new value, then re-read the same consumer. |
| Expected result | One row changes from DEMO-R5-0100 to DEMO-R5-0101. |
| Actual result | All four runs verified the original number, one affected row and the new number on the same consumer ID. |
| Correctness | Both the unique reference and the session ID from Q01 scope the UPDATE. The assigned number differs from the stored value, so the affected-row count proves a change. |
| Viva | An UPDATE locates the row through its key and changes the specified field. |

[Exact SQL module](../../database/queries/Q02_UPDATE.sql)

```sql
-- Q02 UPDATE. Continue in the same owner session and transaction opened by Q01.
SELECT c.consumer_ref, c.contact_phone AS original_contact_phone
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

UPDATE consumer
SET contact_phone = 'DEMO-R5-0101'
WHERE consumer_ref = 'VL-R5-CRUD-001' AND consumer_id = @r5_demo_id;
SET @r5_updated_rows := ROW_COUNT();

SELECT @r5_updated_rows AS updated_rows, c.consumer_id, c.consumer_ref,
       c.contact_phone AS updated_contact_phone
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;
```

## Q03 Delete the unused consumer

| Item | Explanation |
| --- | --- |
| Business objective | Remove the disposable consumer after checking the dependency paths. |
| SQL concept | Keyed DELETE, NOT EXISTS, dependent-row counts and ROLLBACK. |
| Logic | Check for meters, general complaints and bill-linked complaints. The DELETE requires the ID from Q01 and the Q02 update result. It checks meters and direct complaints, then verifies absence before and after rollback. |
| Expected result | All dependency counts are zero. One row is deleted. The reference is absent before and after rollback. |
| Actual result | All four runs returned 0/0/0 dependencies, 1 deleted row and 0 remaining rows both times. |
| Correctness | A meter can carry bills and their complaint contexts, so rejecting meter dependencies protects the indirect path. The database foreign keys remain the final dependency constraint. |
| Viva | ROLLBACK leaves no canonical changes. The engine may still advance an allocated AUTO_INCREMENT value. |

[Exact SQL module](../../database/queries/Q03_DELETE.sql)

```sql
-- Q03 DELETE. Finish the Q01-Q03 owner transaction in the same session.
SELECT c.consumer_ref,
       (SELECT COUNT(*) FROM meter AS m WHERE m.consumer_id = c.consumer_id) AS dependent_meters,
       (SELECT COUNT(*) FROM complaint AS q
        WHERE q.general_consumer_id = c.consumer_id) AS direct_complaints,
       (SELECT COUNT(*) FROM complaint AS q
        INNER JOIN bill AS b ON b.bill_id = q.bill_id
        INNER JOIN meter AS m ON m.meter_id = b.meter_id
        WHERE m.consumer_id = c.consumer_id) AS bill_linked_complaints
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

DELETE FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001' AND consumer_id = @r5_demo_id
  AND @r5_updated_rows = 1
  AND NOT EXISTS (SELECT 1 FROM meter AS m WHERE m.consumer_id = consumer.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM complaint AS q WHERE q.general_consumer_id = consumer.consumer_id);
SET @r5_deleted_rows := ROW_COUNT();

SELECT @r5_deleted_rows AS deleted_rows, COUNT(*) AS remaining_after_delete
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

ROLLBACK;
SET @r5_demo_id := NULL, @r5_updated_rows := NULL;

SELECT COUNT(*) AS remaining_after_rollback
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';
```

## Q04 Billing detail

| Item | Explanation |
| --- | --- |
| Business objective | Trace each bill to the consumer, meter and exact observations used to calculate consumption. |
| SQL concept | INNER JOIN with two roles for the same reading table and exact subtraction. |
| Logic | Join the consumer through the meter. Match the opening and closing roles separately using meter ID and reading month, then subtract the two DECIMAL cumulative values. |
| Expected result | 72 detail rows across September–November. Usage and billed totals match R4. |
| Actual result | All grids contained 72 unique bills, 14,990.128 kWh and INR 71,812.43 billed. |
| Correctness | The composite reading keys preserve bill grain. No tariff-slab or receipt join multiplies the records. |
| Viva | The same reading table has two aliases because the opening and closing readings serve different roles. |

[Exact SQL module](../../database/queries/Q04_JOIN_BILLING.sql)

```sql
-- Q04 INNER JOIN. Return one detail row for every canonical bill.
SELECT b.bill_id, c.consumer_ref, c.full_name AS consumer_name, m.meter_number,
       b.opening_month AS billing_month, r_open.cumulative_kwh AS opening_kwh,
       r_close.cumulative_kwh AS closing_kwh,
       r_close.cumulative_kwh - r_open.cumulative_kwh AS consumption_kwh,
       b.posted_amount_inr AS billed_inr, b.due_on AS due_date
FROM bill AS b
INNER JOIN meter AS m ON m.meter_id = b.meter_id
INNER JOIN consumer AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_reading AS r_open
    ON r_open.meter_id = b.meter_id AND r_open.reading_month = b.opening_month
INNER JOIN meter_reading AS r_close
    ON r_close.meter_id = b.meter_id AND r_close.reading_month = b.closing_month
WHERE b.opening_month >= DATE '2026-09-01' AND b.opening_month < DATE '2026-12-01'
ORDER BY b.opening_month, c.consumer_ref, m.meter_number, b.bill_id;
```

## Q05 Outstanding bills

| Item | Explanation |
| --- | --- |
| Business objective | Show unpaid and partly paid bills and identify which have slipped past the due date. |
| SQL concept | LEFT JOIN, SUM, GROUP BY, COALESCE and CASE. |
| Logic | Group eligible receipts by bill before joining to issued bills. COALESCE turns missing payment totals into zero. Calculate balance once, keep positive balances and assign the payment and overdue labels. |
| Expected result | 39 results, with 18 unpaid, 21 partly paid, 30 overdue and INR 27,707.80 outstanding. |
| Actual result | All runs matched. The included subset billed INR 37,405.27 and received INR 9,697.47, leaving INR 27,707.80. |
| Correctness | Preaggregation preserves one row per bill even with multiple receipts. The cutoff excludes future receipts, a due date equal to the reference date is still within term, and fully settled and zero-value bills have no positive balance. |
| Viva | LEFT JOIN retains unpaid bills. COALESCE supplies a zero total for an absent payment group. |

[Exact SQL module](../../database/queries/Q05_JOIN_OUTSTANDING.sql)

```sql
-- Q05 LEFT JOIN. Reference date: 9 December 2026 end of day in Asia/Kolkata.
WITH payment_totals AS (
    SELECT p.bill_id, SUM(p.amount_inr) AS paid_inr
    FROM payment AS p
    WHERE p.posted_at < TIMESTAMP '2026-12-09 18:30:00'
    GROUP BY p.bill_id
), balances AS (
    SELECT b.bill_id, b.meter_id, b.opening_month, b.due_on,
           b.posted_amount_inr AS billed_inr,
           COALESCE(p.paid_inr, 0.00) AS paid_inr,
           b.posted_amount_inr - COALESCE(p.paid_inr, 0.00) AS outstanding_inr
    FROM bill AS b
    LEFT JOIN payment_totals AS p ON p.bill_id = b.bill_id
    WHERE b.issued_on <= DATE '2026-12-09'
)
SELECT d.bill_id, c.consumer_ref, c.full_name AS consumer_name, m.meter_number,
       d.opening_month AS billing_month, d.due_on AS due_date,
       d.billed_inr, d.paid_inr, d.outstanding_inr,
       CASE WHEN d.paid_inr = 0 THEN 'UNPAID' ELSE 'PARTIALLY_PAID' END AS payment_status,
       CASE WHEN d.due_on < DATE '2026-12-09' THEN 'YES' ELSE 'NO' END AS overdue
FROM balances AS d
INNER JOIN meter AS m ON m.meter_id = d.meter_id
INNER JOIN consumer AS c ON c.consumer_id = m.consumer_id
WHERE d.outstanding_inr > 0
ORDER BY d.due_on, d.bill_id;
```

## Q06 November bills above average usage

| Item | Explanation |
| --- | --- |
| Business objective | Find November bills with consumption strictly above the month-wide bill average. |
| SQL concept | A scalar subquery containing AVG, with a shared monthly population. |
| Logic | The CTE computes each November consumption. The scalar subquery computes one AVG from that same CTE. Each bill is compared with this single DECIMAL result using strict greater-than. |
| Expected result | 11 rows. The 24-bill November population includes zero-use bills and totals 5,358.010 kWh. |
| Actual result | All runs returned 11 rows and a MySQL average of 223.2504167 kWh. The oracle selected membership by comparing against the exact rational mean. |
| Correctness | The SQL compares the AVG result directly without a display ROUND. The fixed-precision inputs preserve exact-value arithmetic and the bill ID breaks ordering ties. |
| Viva | The subquery returns one number from the same rows that the outer query tests. |

[Exact SQL module](../../database/queries/Q06_SUBQUERY_CONSUMPTION.sql)

```sql
-- Q06 Scalar AVG subquery. The November population includes zero-use bills.
WITH november_usage AS (
    SELECT b.bill_id, b.meter_id, b.opening_month,
           r_close.cumulative_kwh - r_open.cumulative_kwh AS consumption_kwh
    FROM bill AS b
    INNER JOIN meter_reading AS r_open
        ON r_open.meter_id = b.meter_id AND r_open.reading_month = b.opening_month
    INNER JOIN meter_reading AS r_close
        ON r_close.meter_id = b.meter_id AND r_close.reading_month = b.closing_month
    WHERE b.opening_month = DATE '2026-11-01'
), cohort AS (
    SELECT (SELECT AVG(n.consumption_kwh) FROM november_usage AS n) AS average_kwh
)
SELECT u.bill_id, c.consumer_ref, c.full_name AS consumer_name, m.meter_number,
       u.opening_month AS billing_month, u.consumption_kwh,
       a.average_kwh AS november_average_kwh
FROM november_usage AS u
INNER JOIN meter AS m ON m.meter_id = u.meter_id
INNER JOIN consumer AS c ON c.consumer_id = m.consumer_id
CROSS JOIN cohort AS a
WHERE u.consumption_kwh > a.average_kwh
ORDER BY u.consumption_kwh DESC, u.bill_id;
```

## Q07 Consumers with unresolved complaints

| Item | Explanation |
| --- | --- |
| Business objective | List consumers who still have an open or in-progress complaint. |
| SQL concept | A correlated EXISTS subquery with two ownership paths. |
| Logic | The subquery matches the outer consumer either through general_consumer_id or through the bill’s meter. It considers OPEN and IN_PROGRESS. |
| Expected result | 9 distinct consumers. |
| Actual result | All four grids matched the nine names. Six distinct consumers qualified directly and six through bills, with three in both paths. |
| Correctness | Left joins preserve general complaints with no bill. EXISTS gives a yes/no result for each outer consumer, regardless of how many complaints qualify. |
| Viva | EXISTS answers whether at least one matching row exists, and the WHERE clause refers back to the outer consumer. |

[Exact SQL module](../../database/queries/Q07_SUBQUERY_COMPLAINTS.sql)

```sql
-- Q07 Correlated EXISTS. Return a consumer once if either complaint path qualifies.
SELECT c.consumer_ref, c.full_name AS consumer_name
FROM consumer AS c
WHERE EXISTS (
    SELECT 1
    FROM complaint AS q
    LEFT JOIN bill AS b ON b.bill_id = q.bill_id
    LEFT JOIN meter AS m ON m.meter_id = b.meter_id
    WHERE q.status IN ('OPEN', 'IN_PROGRESS')
      AND (q.general_consumer_id = c.consumer_id OR m.consumer_id = c.consumer_id)
)
ORDER BY c.consumer_ref;
```

## Q08 November consumption above 500 kWh

| Item | Explanation |
| --- | --- |
| Business objective | Identify high-use consumers after combining the electricity consumed across their meters. |
| SQL concept | GROUP BY, SUM, COUNT(DISTINCT) and HAVING. |
| Logic | Compute use from each billed pair of readings, group the November rows by consumer and keep totals strictly above 500 kWh. Display how many distinct meters contributed. |
| Expected result | 4 consumers, including two whose individual meters each fall below 500 kWh. |
| Actual result | All grids matched C009 at 756.735 kWh, C013 at 645.125, C004 at 554.500, and C001 at 535.375. |
| Correctness | WHERE selects the billing month before grouping. HAVING filters the group after SUM. The name and reference are explicitly grouped to comply with ONLY_FULL_GROUP_BY. No tariff or payment joins can inflate consumption. |
| Viva | A per-meter filter would miss C001 and C004. HAVING tests each combined consumer total. |

[Exact SQL module](../../database/queries/Q08_GROUP_BY_HAVING.sql)

```sql
-- Q08 GROUP BY and HAVING. Combine November usage across each consumer's meters.
SELECT c.consumer_ref, c.full_name AS consumer_name,
       COUNT(DISTINCT m.meter_id) AS billed_meters,
       SUM(r_close.cumulative_kwh - r_open.cumulative_kwh) AS total_consumption_kwh
FROM consumer AS c
INNER JOIN meter AS m ON m.consumer_id = c.consumer_id
INNER JOIN bill AS b ON b.meter_id = m.meter_id
INNER JOIN meter_reading AS r_open
    ON r_open.meter_id = b.meter_id AND r_open.reading_month = b.opening_month
INNER JOIN meter_reading AS r_close
    ON r_close.meter_id = b.meter_id AND r_close.reading_month = b.closing_month
WHERE b.opening_month = DATE '2026-11-01'
GROUP BY c.consumer_id, c.consumer_ref, c.full_name
HAVING SUM(r_close.cumulative_kwh - r_open.cumulative_kwh) > 500.000
ORDER BY total_consumption_kwh DESC, c.consumer_ref;
```
