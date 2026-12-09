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
