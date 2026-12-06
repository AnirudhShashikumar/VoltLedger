-- Q07 | Find consumers with at least one unresolved case at the fixed cutoff.
-- The three complaint anchors are mutually exclusive. The greatest sequence is current.
SELECT c.consumer_ref, c.display_name AS consumer_name
FROM consumers AS c
WHERE EXISTS (
    SELECT 1
    FROM complaints AS q
    LEFT JOIN meters AS context_meter ON context_meter.meter_id = q.context_meter_id
    LEFT JOIN bills AS context_bill ON context_bill.bill_id = q.context_bill_id
    LEFT JOIN meters AS bill_meter ON bill_meter.meter_id = context_bill.meter_id
    INNER JOIN complaint_events AS current_event
        ON current_event.complaint_id = q.complaint_id
       AND current_event.event_seq = (
           SELECT MAX(e.event_seq)
           FROM complaint_events AS e
           WHERE e.complaint_id = q.complaint_id
             AND e.event_at <= TIMESTAMP '2026-12-06 06:30:00'
       )
    WHERE COALESCE(q.general_consumer_id, context_meter.consumer_id, bill_meter.consumer_id) = c.consumer_id
      AND current_event.new_status IN ('OPEN', 'IN_PROGRESS')
)
ORDER BY c.consumer_ref;
