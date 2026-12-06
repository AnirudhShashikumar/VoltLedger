-- Q06 | Find November meter-months above the same cohort's average usage.
WITH november_usage AS (
    SELECT b.bill_id, b.meter_id, b.billing_month,
           closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh
    FROM bills AS b
    INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
    INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
    WHERE b.billing_month = DATE '2026-11-01'
),
compared AS (
    SELECT meter_id, bill_id, billing_month, consumption_kwh,
           (SELECT AVG(CAST(consumption_kwh AS DECIMAL(32, 12)))
            FROM november_usage) AS cohort_average_kwh
    FROM november_usage
)
SELECT c.display_name AS consumer_name, m.serial_number AS meter_serial,
       u.billing_month, u.consumption_kwh,
       ROUND(u.cohort_average_kwh, 3) AS cohort_average_kwh
FROM compared AS u
INNER JOIN meters AS m ON m.meter_id = u.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
WHERE u.consumption_kwh > u.cohort_average_kwh
ORDER BY u.consumption_kwh DESC, m.serial_number, u.bill_id;
