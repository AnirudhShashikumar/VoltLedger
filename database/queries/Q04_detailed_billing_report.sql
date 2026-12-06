-- Q04 | Trace each issued bill to its consumer, meter, recorded inputs and tariff.
SELECT b.bill_ref, c.consumer_ref, c.display_name AS consumer_name,
       m.serial_number AS meter_serial, b.billing_month,
       opening.cumulative_kwh AS opening_kwh, closing.cumulative_kwh AS closing_kwh,
       closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh,
       t.version_ref AS tariff_version, b.posted_total_inr AS billed_inr, b.due_date
FROM bills AS b
INNER JOIN meters AS m ON m.meter_id = b.meter_id
INNER JOIN consumers AS c ON c.consumer_id = m.consumer_id
INNER JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
INNER JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
INNER JOIN tariff_versions AS t ON t.tariff_version_id = b.tariff_version_id
WHERE b.billing_month >= DATE '2026-10-01'
  AND b.billing_month < DATE '2026-12-01'
ORDER BY b.billing_month, c.consumer_ref, m.serial_number, b.bill_ref;
