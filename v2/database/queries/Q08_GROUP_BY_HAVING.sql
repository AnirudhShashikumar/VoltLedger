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
