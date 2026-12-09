-- R4 read-only assertions. Run in the same consistent snapshot as the row export.
SET @vl_r4_as_of = DATE '2026-12-09';
SET @vl_r4_cutoff_utc = TIMESTAMP '2026-12-09 18:30:00';

SELECT 'COUNT', 'consumer', COUNT(*) FROM consumer
UNION ALL SELECT 'COUNT', 'meter', COUNT(*) FROM meter
UNION ALL SELECT 'COUNT', 'meter_reading', COUNT(*) FROM meter_reading
UNION ALL SELECT 'COUNT', 'tariff', COUNT(*) FROM tariff
UNION ALL SELECT 'COUNT', 'bill', COUNT(*) FROM bill
UNION ALL SELECT 'COUNT', 'payment', COUNT(*) FROM payment
UNION ALL SELECT 'COUNT', 'complaint', COUNT(*) FROM complaint;

SELECT 'ASSERT', 'pk_consumer', COUNT(*) - COUNT(DISTINCT consumer_id) FROM consumer
UNION ALL SELECT 'ASSERT', 'pk_meter', COUNT(*) - COUNT(DISTINCT meter_id) FROM meter
UNION ALL SELECT 'ASSERT', 'pk_meter_reading', COUNT(*) - COUNT(DISTINCT meter_id, reading_month) FROM meter_reading
UNION ALL SELECT 'ASSERT', 'pk_tariff', COUNT(*) - COUNT(DISTINCT tariff_id) FROM tariff
UNION ALL SELECT 'ASSERT', 'pk_bill', COUNT(*) - COUNT(DISTINCT bill_id) FROM bill
UNION ALL SELECT 'ASSERT', 'pk_payment', COUNT(*) - COUNT(DISTINCT payment_id) FROM payment
UNION ALL SELECT 'ASSERT', 'pk_complaint', COUNT(*) - COUNT(DISTINCT complaint_id) FROM complaint
UNION ALL SELECT 'ASSERT', 'ak_consumer_ref', COUNT(*) - COUNT(DISTINCT consumer_ref) FROM consumer
UNION ALL SELECT 'ASSERT', 'ak_meter_number', COUNT(*) - COUNT(DISTINCT meter_number) FROM meter
UNION ALL SELECT 'ASSERT', 'ak_tariff_breakpoint', COUNT(*) - COUNT(DISTINCT effective_month, lower_kwh) FROM tariff
UNION ALL SELECT 'ASSERT', 'ak_bill_opening', COUNT(*) - COUNT(DISTINCT meter_id, opening_month) FROM bill
UNION ALL SELECT 'ASSERT', 'ak_bill_closing', COUNT(*) - COUNT(DISTINCT meter_id, closing_month) FROM bill
UNION ALL SELECT 'ASSERT', 'ak_payment_receipt', COUNT(*) - COUNT(DISTINCT receipt_ref) FROM payment;

SELECT 'ASSERT', 'fk_meter_consumer', COUNT(*) FROM meter m
LEFT JOIN consumer c ON c.consumer_id = m.consumer_id WHERE c.consumer_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_reading_meter', COUNT(*) FROM meter_reading r
LEFT JOIN meter m ON m.meter_id = r.meter_id WHERE m.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_bill_meter', COUNT(*) FROM bill b
LEFT JOIN meter m ON m.meter_id = b.meter_id WHERE m.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_bill_opening', COUNT(*) FROM bill b
LEFT JOIN meter_reading r ON (r.meter_id, r.reading_month) = (b.meter_id, b.opening_month)
WHERE r.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_bill_closing', COUNT(*) FROM bill b
LEFT JOIN meter_reading r ON (r.meter_id, r.reading_month) = (b.meter_id, b.closing_month)
WHERE r.meter_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_payment_bill', COUNT(*) FROM payment p
LEFT JOIN bill b ON b.bill_id = p.bill_id WHERE b.bill_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_complaint_consumer', COUNT(*) FROM complaint q
LEFT JOIN consumer c ON c.consumer_id = q.general_consumer_id
WHERE q.general_consumer_id IS NOT NULL AND c.consumer_id IS NULL
UNION ALL SELECT 'ASSERT', 'fk_complaint_bill', COUNT(*) FROM complaint q
LEFT JOIN bill b ON b.bill_id = q.bill_id WHERE q.bill_id IS NOT NULL AND b.bill_id IS NULL;

WITH observation_order AS (
    SELECT meter_id, reading_month, cumulative_kwh, recorded_at,
           LAG(cumulative_kwh) OVER (PARTITION BY meter_id ORDER BY reading_month) AS previous_kwh
    FROM meter_reading
), tariff_order AS (
    SELECT effective_month, lower_kwh, rate_inr_per_kwh,
           LAG(rate_inr_per_kwh) OVER (PARTITION BY effective_month ORDER BY lower_kwh) AS previous_rate
    FROM tariff
), schedules AS (
    SELECT effective_month, COUNT(*) AS bands, MIN(lower_kwh) AS first_lower,
           MIN(rate_inr_per_kwh) AS minimum_rate, MAX(rate_inr_per_kwh) AS maximum_rate,
           SUM(CASE WHEN rate_inr_per_kwh < previous_rate THEN 1 ELSE 0 END) AS drops
    FROM tariff_order GROUP BY effective_month
), owner_path AS (
    SELECT q.*, COALESCE(q.general_consumer_id, m.consumer_id) AS owner_id, b.issued_on
    FROM complaint q LEFT JOIN bill b ON b.bill_id = q.bill_id
    LEFT JOIN meter m ON m.meter_id = b.meter_id
)
SELECT 'ASSERT', 'reading_chronology', COUNT(*) FROM observation_order WHERE cumulative_kwh < previous_kwh
UNION ALL SELECT 'ASSERT', 'reading_month_and_cutoff', COUNT(*) FROM meter_reading
WHERE DAYOFMONTH(reading_month) <> 1 OR cumulative_kwh < 0 OR recorded_at >= @vl_r4_cutoff_utc
   OR DATE(recorded_at + INTERVAL 330 MINUTE) < reading_month
UNION ALL SELECT 'ASSERT', 'reading_installation', COUNT(*) FROM meter_reading r
JOIN meter m ON m.meter_id = r.meter_id WHERE r.reading_month < m.installed_on
UNION ALL SELECT 'ASSERT', 'reading_coverage', COUNT(*) FROM (
    SELECT m.meter_id FROM meter m LEFT JOIN meter_reading r ON r.meter_id = m.meter_id
    GROUP BY m.meter_id
    HAVING COUNT(r.reading_month) <> 4 OR MIN(r.reading_month) <> DATE '2026-09-01'
        OR MAX(r.reading_month) <> DATE '2026-12-01'
) AS missing
UNION ALL SELECT 'ASSERT', 'complete_progressive_schedules', COUNT(*) FROM schedules
WHERE DAYOFMONTH(effective_month) <> 1 OR bands <> 4 OR first_lower <> 0
   OR minimum_rate <= 0 OR minimum_rate = maximum_rate OR drops > 0
UNION ALL SELECT 'ASSERT', 'billing_period_coverage', COUNT(*) FROM (
    SELECT m.meter_id FROM meter m LEFT JOIN bill b ON b.meter_id = m.meter_id
    GROUP BY m.meter_id
    HAVING COUNT(b.opening_month) <> 3 OR MIN(b.opening_month) <> DATE '2026-09-01'
        OR MAX(b.opening_month) <> DATE '2026-11-01'
) AS missing
UNION ALL SELECT 'ASSERT', 'generated_closing_and_issue_dates', COUNT(*) FROM bill
WHERE closing_month <> DATE_ADD(opening_month, INTERVAL 1 MONTH)
   OR issued_on < closing_month OR issued_on > @vl_r4_as_of OR due_on <= issued_on
UNION ALL SELECT 'ASSERT', 'historical_tariff_month', COUNT(*) FROM bill b
WHERE NOT ((SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month)
           <=> b.opening_month)
UNION ALL SELECT 'ASSERT', 'payment_eligibility', COUNT(*) FROM payment p JOIN bill b ON b.bill_id = p.bill_id
WHERE p.amount_inr <= 0 OR p.posted_at >= @vl_r4_cutoff_utc
   OR DATE(p.posted_at + INTERVAL 330 MINUTE) < b.issued_on
UNION ALL SELECT 'ASSERT', 'complaint_ownership', COUNT(*) FROM owner_path q
LEFT JOIN consumer c ON c.consumer_id = q.owner_id
WHERE (q.general_consumer_id IS NULL) = (q.bill_id IS NULL) OR c.consumer_id IS NULL
UNION ALL SELECT 'ASSERT', 'complaint_resolution_and_dates', COUNT(*) FROM owner_path
WHERE opened_at >= @vl_r4_cutoff_utc
   OR (bill_id IS NOT NULL AND DATE(opened_at + INTERVAL 330 MINUTE) < issued_on)
   OR NOT (status IN ('OPEN', 'IN_PROGRESS') AND resolved_at IS NULL AND resolution_note IS NULL
           OR status = 'RESOLVED' AND resolved_at IS NOT NULL AND resolved_at >= opened_at
              AND resolved_at < @vl_r4_cutoff_utc AND resolution_note IS NOT NULL
              AND CHAR_LENGTH(TRIM(resolution_note)) > 0)
UNION ALL SELECT 'ASSERT', 'reserved_or_nonfixture_consumers', COUNT(*) FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001' OR consumer_ref NOT LIKE 'VL-R4-C%'
   OR contact_email NOT LIKE '%@voltledger.example.invalid' OR contact_email IS NULL
   OR contact_phone NOT LIKE 'DEMO-PHONE-%'
UNION ALL SELECT 'ASSERT', 'retired_meter_data_coverage', COUNT(*) FROM meter
WHERE status = 'RETIRED' AND meter_id <> 24;

-- Detail rows independently repriced by the verifier, with the rounded result for each slab.
WITH usage_input AS (
    SELECT b.bill_id, o.cumulative_kwh AS opening_kwh, c.cumulative_kwh AS closing_kwh,
           c.cumulative_kwh - o.cumulative_kwh AS used_kwh, b.posted_amount_inr,
           (SELECT MAX(t.effective_month) FROM tariff t WHERE t.effective_month <= b.opening_month) AS applied
    FROM bill b
    JOIN meter_reading o ON (o.meter_id, o.reading_month) = (b.meter_id, b.opening_month)
    JOIN meter_reading c ON (c.meter_id, c.reading_month) = (b.meter_id, b.closing_month)
), bands AS (
    SELECT effective_month, lower_kwh, rate_inr_per_kwh,
           LEAD(lower_kwh) OVER (PARTITION BY effective_month ORDER BY lower_kwh) AS upper_kwh
    FROM tariff
), allocations AS (
    SELECT u.*, s.lower_kwh, s.upper_kwh, s.rate_inr_per_kwh,
           GREATEST(0.000, LEAST(u.used_kwh, COALESCE(s.upper_kwh, u.used_kwh)) - s.lower_kwh) AS slab_kwh
    FROM usage_input u JOIN bands s ON s.effective_month = u.applied
)
SELECT 'SLAB', bill_id, applied, opening_kwh, closing_kwh, used_kwh,
       lower_kwh, upper_kwh, rate_inr_per_kwh, slab_kwh,
       ROUND(slab_kwh * rate_inr_per_kwh, 2), posted_amount_inr
FROM allocations ORDER BY bill_id, lower_kwh;

WITH receipts AS (
    SELECT bill_id, COUNT(*) AS receipt_count, SUM(amount_inr) AS paid
    FROM payment WHERE posted_at < @vl_r4_cutoff_utc GROUP BY bill_id
), ledger AS (
    SELECT b.bill_id, b.posted_amount_inr AS billed, b.due_on,
           c.cumulative_kwh - o.cumulative_kwh AS used_kwh,
           COALESCE(r.paid, 0.00) AS paid, COALESCE(r.receipt_count, 0) AS receipt_count,
           b.posted_amount_inr - COALESCE(r.paid, 0.00) AS outstanding
    FROM bill b
    JOIN meter_reading o ON (o.meter_id, o.reading_month) = (b.meter_id, b.opening_month)
    JOIN meter_reading c ON (c.meter_id, c.reading_month) = (b.meter_id, b.closing_month)
    LEFT JOIN receipts r ON r.bill_id = b.bill_id
    WHERE b.issued_on <= @vl_r4_as_of
)
SELECT 'METRIC', 'consumption_kwh', SUM(used_kwh) FROM ledger
UNION ALL SELECT 'METRIC', 'billed_inr', SUM(billed) FROM ledger
UNION ALL SELECT 'METRIC', 'paid_inr', SUM(paid) FROM ledger
UNION ALL SELECT 'METRIC', 'outstanding_inr', SUM(outstanding) FROM ledger
UNION ALL SELECT 'METRIC', 'collection_efficiency_pct', ROUND(100.0000 * SUM(paid) / NULLIF(SUM(billed), 0), 4) FROM ledger
UNION ALL SELECT 'METRIC', 'paid_positive_bills', COUNT(*) FROM ledger WHERE billed > 0 AND outstanding = 0
UNION ALL SELECT 'METRIC', 'partial_bills', COUNT(*) FROM ledger WHERE paid > 0 AND outstanding > 0
UNION ALL SELECT 'METRIC', 'unpaid_positive_bills', COUNT(*) FROM ledger WHERE billed > 0 AND paid = 0
UNION ALL SELECT 'METRIC', 'zero_value_bills', COUNT(*) FROM ledger WHERE billed = 0
UNION ALL SELECT 'METRIC', 'overdue_outstanding_bills', COUNT(*) FROM ledger WHERE outstanding > 0 AND due_on < @vl_r4_as_of
UNION ALL SELECT 'METRIC', 'multiple_payment_bills', COUNT(*) FROM ledger WHERE receipt_count > 1
UNION ALL SELECT 'METRIC', 'on_time_payments', COUNT(*) FROM payment p JOIN bill b ON b.bill_id = p.bill_id
WHERE p.posted_at < @vl_r4_cutoff_utc AND DATE(p.posted_at + INTERVAL 330 MINUTE) <= b.due_on
UNION ALL SELECT 'METRIC', 'late_payments', COUNT(*) FROM payment p JOIN bill b ON b.bill_id = p.bill_id
WHERE p.posted_at < @vl_r4_cutoff_utc AND DATE(p.posted_at + INTERVAL 330 MINUTE) > b.due_on
UNION ALL SELECT 'ASSERT', 'no_overpayment_or_zero_bill_receipts', COUNT(*) FROM ledger
WHERE billed < paid OR (billed = 0 AND receipt_count > 0)
UNION ALL SELECT 'ASSERT', 'sql_ledger_reconciles', IF(SUM(billed) = SUM(paid) + SUM(outstanding), 0, 1) FROM ledger;
