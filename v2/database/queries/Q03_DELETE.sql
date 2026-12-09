-- Q03 DELETE. Finish the Q01-Q03 owner transaction in the same session.
SELECT c.consumer_ref,
       (SELECT COUNT(*) FROM meter AS m WHERE m.consumer_id = c.consumer_id) AS dependent_meters,
       (SELECT COUNT(*) FROM complaint AS q
        WHERE q.general_consumer_id = c.consumer_id) AS direct_complaints,
       (SELECT COUNT(*) FROM complaint AS q
        INNER JOIN bill AS b ON b.bill_id = q.bill_id
        INNER JOIN meter AS m ON m.meter_id = b.meter_id
        WHERE m.consumer_id = c.consumer_id) AS bill_linked_complaints
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

DELETE FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001' AND consumer_id = @r5_demo_id
  AND @r5_updated_rows = 1
  AND NOT EXISTS (SELECT 1 FROM meter AS m WHERE m.consumer_id = consumer.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM complaint AS q WHERE q.general_consumer_id = consumer.consumer_id);
SET @r5_deleted_rows := ROW_COUNT();

SELECT @r5_deleted_rows AS deleted_rows, COUNT(*) AS remaining_after_delete
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

ROLLBACK;
SET @r5_demo_id := NULL, @r5_updated_rows := NULL;

SELECT COUNT(*) AS remaining_after_rollback
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';
