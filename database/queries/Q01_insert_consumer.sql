-- Q01 | Register one synthetic consumer
-- Start Q01-Q03 in a dedicated session. Q03 ends this transaction.
-- Capture ROW_COUNT() on the line immediately after the mutation.
SET @voltledger_d5_consumer_id = NULL;
START TRANSACTION;

INSERT INTO consumers (consumer_ref, display_name, contact_phone)
VALUES ('CV-D5-CRUD', 'Ila Meravan', '+1-202-555-0100');
SET @voltledger_d5_inserted_rows = ROW_COUNT();
SET @voltledger_d5_consumer_id = IF(@voltledger_d5_inserted_rows = 1, LAST_INSERT_ID(), NULL);

-- Supporting verification of the affected row and applied default.
SELECT @voltledger_d5_inserted_rows AS inserted_rows,
       consumer_id, consumer_ref, display_name AS consumer_name, contact_phone, operational_state
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;
