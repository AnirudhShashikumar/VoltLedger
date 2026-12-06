-- Read-only secondary D4 check. Run against an already loaded demo schema.
-- MySQL independently prices its stored DECIMAL inputs and compares every line.
WITH pinned AS (
    SELECT b.bill_id, b.tariff_version_id, b.posted_total_inr, t.configured_fixed_inr,
           closing.cumulative_kwh - opening.cumulative_kwh AS consumption_kwh
    FROM bills AS b
    JOIN meter_readings AS opening ON opening.reading_id = b.opening_reading_id
    JOIN meter_readings AS closing ON closing.reading_id = b.closing_reading_id
    JOIN tariff_versions AS t ON t.tariff_version_id = b.tariff_version_id
),
allocated AS (
    SELECT p.bill_id, s.slab_id, s.rate_inr_per_kwh,
           GREATEST(0.000, LEAST(p.consumption_kwh, COALESCE(s.upper_kwh, p.consumption_kwh)) - s.lower_kwh) AS kwh
    FROM pinned AS p
    JOIN tariff_slabs AS s ON s.tariff_version_id = p.tariff_version_id
),
expected_lines AS (
    SELECT bill_id, NULL AS slab_id, configured_fixed_inr AS amount FROM pinned
    UNION ALL
    SELECT bill_id, slab_id, ROUND(kwh * rate_inr_per_kwh, 2) FROM allocated WHERE kwh > 0
),
expected_totals AS (
    SELECT bill_id, SUM(amount) AS total FROM expected_lines GROUP BY bill_id
),
allocations AS (
    SELECT bill_id, SUM(kwh) AS kwh FROM allocated GROUP BY bill_id
),
payments_by_bill AS (
    SELECT bill_id, SUM(posted_inr) AS paid FROM payments GROUP BY bill_id
)
SELECT 'bill items with a missing or wrong amount' AS check_name, COUNT(*) AS violations
FROM expected_lines AS x
LEFT JOIN bill_items AS i ON i.bill_id = x.bill_id AND i.slab_id <=> x.slab_id
WHERE i.line_no IS NULL OR i.posted_line_inr <> x.amount
UNION ALL
SELECT 'unexpected bill items', COUNT(*)
FROM bill_items AS i
LEFT JOIN expected_lines AS x ON x.bill_id = i.bill_id AND x.slab_id <=> i.slab_id
WHERE x.bill_id IS NULL
UNION ALL
SELECT 'usage not fully allocated', COUNT(*)
FROM pinned AS p
LEFT JOIN allocations AS a ON a.bill_id = p.bill_id
WHERE a.bill_id IS NULL OR p.consumption_kwh <> a.kwh
UNION ALL
SELECT 'bill totals that differ from the recomputed sums', COUNT(*)
FROM pinned AS p
LEFT JOIN expected_totals AS e ON e.bill_id = p.bill_id
WHERE e.bill_id IS NULL OR p.posted_total_inr <> e.total
UNION ALL
SELECT 'negative outstanding balances', COUNT(*)
FROM pinned AS p
LEFT JOIN payments_by_bill AS paid ON paid.bill_id = p.bill_id
WHERE p.posted_total_inr < COALESCE(paid.paid, 0)
UNION ALL
SELECT 'reserved D5 reference unexpectedly present', COUNT(*)
FROM consumers WHERE consumer_ref = 'CV-D5-CRUD';

-- This is a ledger control total, separate from the assessed customer queries.
SELECT (SELECT COUNT(*) FROM bills) AS bills,
       (SELECT COUNT(*) FROM bill_items) AS bill_items,
       (SELECT COUNT(*) FROM payments) AS payments,
       (SELECT SUM(posted_total_inr) FROM bills) AS billed_inr,
       (SELECT SUM(posted_inr) FROM payments) AS paid_inr,
       (SELECT SUM(posted_total_inr) FROM bills) - (SELECT SUM(posted_inr) FROM payments) AS outstanding_inr;
