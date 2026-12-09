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
