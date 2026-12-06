-- Q03 | Delete the same unused consumer
-- Direct dependency checks cover historical enrollment and all indirect meter-owned data.
-- Supporting verification of eligibility before DELETE.
SELECT c.consumer_ref, c.operational_state,
       (SELECT COUNT(*) FROM user_accounts AS a WHERE a.consumer_id = c.consumer_id) AS account_count,
       (SELECT COUNT(*) FROM enrollment_invitations AS i WHERE i.consumer_id = c.consumer_id) AS invitation_count,
       (SELECT COUNT(*) FROM meters AS m WHERE m.consumer_id = c.consumer_id) AS meter_count,
       (SELECT COUNT(*) FROM complaints AS q WHERE q.general_consumer_id = c.consumer_id) AS direct_complaint_count
FROM consumers AS c
WHERE c.consumer_ref = 'CV-D5-CRUD'
  AND c.consumer_id = @voltledger_d5_consumer_id;

DELETE FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD'
  AND consumer_id = @voltledger_d5_consumer_id
  AND operational_state = 'ACTIVE'
  AND NOT EXISTS (SELECT 1 FROM user_accounts AS a WHERE a.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM enrollment_invitations AS i WHERE i.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM meters AS m WHERE m.consumer_id = consumers.consumer_id)
  AND NOT EXISTS (SELECT 1 FROM complaints AS q WHERE q.general_consumer_id = consumers.consumer_id);
SET @voltledger_d5_deleted_rows = ROW_COUNT();

-- Verify the effect of DELETE before ending the transaction.
SELECT @voltledger_d5_deleted_rows AS deleted_rows,
       COUNT(*) AS remaining_demo_rows
FROM consumers
WHERE consumer_ref = 'CV-D5-CRUD';

ROLLBACK;
SET @voltledger_d5_consumer_id = NULL;
