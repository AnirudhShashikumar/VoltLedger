-- Q01 INSERT. Run Q01, Q02 and Q03 in order in a fresh V2 owner session with stop-on-error.
START TRANSACTION;
SET @r5_demo_id := NULL, @r5_updated_rows := NULL;

SELECT COUNT(*) AS existing_demo_consumers
FROM consumer
WHERE consumer_ref = 'VL-R5-CRUD-001';

INSERT INTO consumer (consumer_ref, full_name, contact_phone, contact_email, postal_address)
VALUES ('VL-R5-CRUD-001', 'R5 Workshop Desk', 'DEMO-R5-0100',
        'demo-r5@voltledger.example.invalid', 'Assessed SQL Demo Ward, Bengaluru');
SET @r5_inserted_rows := ROW_COUNT();
SET @r5_demo_id := IF(@r5_inserted_rows = 1, LAST_INSERT_ID(), NULL);

SELECT @r5_inserted_rows AS inserted_rows, c.consumer_id, c.consumer_ref,
       c.full_name AS consumer_name, c.contact_phone, c.status
FROM consumer AS c
WHERE c.consumer_ref = 'VL-R5-CRUD-001' AND c.consumer_id = @r5_demo_id;
