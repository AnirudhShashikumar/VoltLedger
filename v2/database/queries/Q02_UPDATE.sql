-- Q02 UPDATE. Continue in the same owner session and transaction opened by Q01.
SELECT c.consumer_ref, c.contact_phone AS original_contact_phone
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;

UPDATE consumer
SET contact_phone = 'DEMO-R5-0101'
WHERE consumer_ref = 'VL-R5-CRUD-001' AND consumer_id = @r5_demo_id;
SET @r5_updated_rows := ROW_COUNT();

SELECT @r5_updated_rows AS updated_rows, c.consumer_id, c.consumer_ref,
       c.contact_phone AS updated_contact_phone
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;
