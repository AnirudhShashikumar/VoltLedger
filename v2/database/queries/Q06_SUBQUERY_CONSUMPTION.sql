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
