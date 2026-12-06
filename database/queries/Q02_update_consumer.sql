-- Q02 | Update the registered consumer's contact number
-- Continue in the Q01 session. Keep the default state and persisted identity.
SET @voltledger_d5_old_phone = (
    SELECT contact_phone
    FROM consumers
    WHERE consumer_ref = 'CV-D5-CRUD'
      AND consumer_id = @voltledger_d5_consumer_id
);

-- Supporting verification before the change.
SELECT consumer_ref, @voltledger_d5_old_phone AS original_contact_phone
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;

UPDATE consumers
SET contact_phone = '+1-202-555-0101'
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id
  AND contact_phone = '+1-202-555-0100';
SET @voltledger_d5_updated_rows = ROW_COUNT();

-- Supporting verification after the change.
SELECT @voltledger_d5_updated_rows AS updated_rows,
       consumer_id, consumer_ref, display_name AS consumer_name, operational_state,
       @voltledger_d5_old_phone AS previous_contact_phone, contact_phone AS updated_contact_phone
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id;
