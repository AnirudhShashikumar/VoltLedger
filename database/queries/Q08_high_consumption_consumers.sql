-- Q08 | Find consumers whose combined metered November usage exceeds 300 kWh.
SELECT c.consumer_ref, c.display_name AS consumer_name,
       COUNT(DISTINCT b.meter_id) AS billed_meters,
       SUM(closing.cumulative_kwh - opening.cumulative_kwh) AS total_consumption_kwh,
       SUM(b.posted_total_inr) AS total_billed_inr
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
WHERE b.billing_month = DATE '2026-11-01'
GROUP BY c.consumer_id, c.consumer_ref, c.display_name
HAVING SUM(closing.cumulative_kwh - opening.cumulative_kwh) > 300.000
ORDER BY total_consumption_kwh DESC, c.consumer_ref;
