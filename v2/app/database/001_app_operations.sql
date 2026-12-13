-- Application-only DEFINER routines. Install exclusively with the scoped app installer.
DELIMITER $$
CREATE PROCEDURE app_create_consumer(
  IN ref VARCHAR(24), IN person VARCHAR(120), IN phone VARCHAR(24),
  IN email VARCHAR(254), IN address VARCHAR(255)
)
SQL SECURITY DEFINER
BEGIN
  INSERT INTO consumer(consumer_ref, full_name, contact_phone, contact_email, postal_address)
  VALUES (ref, person, phone, email, address);
  SELECT LAST_INSERT_ID() AS consumer_id;
END$$

CREATE PROCEDURE app_update_consumer(
  IN id INT UNSIGNED, IN previous CHAR(64), IN person VARCHAR(120),
  IN phone VARCHAR(24), IN email VARCHAR(254), IN address VARCHAR(255), IN next_status VARCHAR(8)
)
SQL SECURITY DEFINER
BEGIN
  DECLARE revision CHAR(64) DEFAULT NULL;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
  START TRANSACTION;
  SELECT SHA2(JSON_ARRAY(full_name, contact_phone, contact_email, postal_address, status),256)
    INTO revision FROM consumer WHERE consumer_id=id FOR UPDATE;
  IF revision IS NULL OR NOT (revision <=> previous) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Consumer changed or was removed';
  END IF;
  UPDATE consumer SET full_name=person, contact_phone=phone, contact_email=email,
    postal_address=address, status=next_status WHERE consumer_id=id;
  COMMIT;
END$$

CREATE PROCEDURE app_delete_consumer(IN id INT UNSIGNED)
SQL SECURITY DEFINER
BEGIN
  DECLARE ref VARCHAR(24) DEFAULT NULL;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
  START TRANSACTION;
  SELECT consumer_ref INTO ref FROM consumer WHERE consumer_id=id FOR UPDATE;
  IF ref IS NULL THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Consumer is unavailable';
  END IF;
  IF EXISTS(SELECT 1 FROM meter WHERE consumer_id=id)
      OR EXISTS(SELECT 1 FROM complaint WHERE general_consumer_id=id) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Consumer has dependent records';
  END IF;
  IF LEFT(ref,6)='VL-R4-' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Canonical consumers are preserved';
  END IF;
  DELETE FROM consumer WHERE consumer_id=id;
  COMMIT;
END$$

CREATE PROCEDURE app_register_meter(IN owner_id INT UNSIGNED, IN meter_ref VARCHAR(32), IN installed DATE)
SQL SECURITY DEFINER
BEGIN
  DECLARE owner_status VARCHAR(8) DEFAULT NULL;
  DECLARE new_meter_id INT UNSIGNED;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
  START TRANSACTION;
  SELECT status INTO owner_status FROM consumer WHERE consumer_id=owner_id FOR UPDATE;
  IF owner_status IS NULL OR owner_status <> 'ACTIVE' THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Meter owner must be active';
  END IF;
  IF installed IS NULL OR installed > DATE(DATE_ADD(UTC_TIMESTAMP(), INTERVAL 330 MINUTE)) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Meter installation date is invalid';
  END IF;
  INSERT INTO meter(consumer_id,meter_number,installed_on) VALUES(owner_id,meter_ref,installed);
  SET new_meter_id=LAST_INSERT_ID();
  COMMIT;
  SELECT new_meter_id AS meter_id;
END$$

CREATE PROCEDURE app_retire_meter(IN id INT UNSIGNED)
SQL SECURITY DEFINER
BEGIN
  UPDATE meter SET status='RETIRED' WHERE meter_id=id AND status='ACTIVE';
  IF ROW_COUNT() <> 1 THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Meter is unavailable or already retired';
  END IF;
END$$
DELIMITER ;
