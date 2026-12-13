-- Run from an authenticated local administrator session after both bootstraps complete.
-- Exact procedure and account grants. Routine names are literal, outside schema wildcard syntax.
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`app_create_consumer` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`app_update_consumer` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`app_delete_consumer` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`app_register_meter` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`app_retire_meter` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`record_reading` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`publish_tariff` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`issue_bill` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`post_payment` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`transition_complaint` TO 'voltledger_v2_app_test_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_test`.`file_complaint` TO 'voltledger_v2_app_test_consumer'@'localhost';

GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`app_create_consumer` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`app_update_consumer` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`app_delete_consumer` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`app_register_meter` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`app_retire_meter` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`record_reading` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`publish_tariff` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`issue_bill` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`post_payment` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`transition_complaint` TO 'voltledger_v2_app_dev_admin'@'localhost';
GRANT EXECUTE ON PROCEDURE `voltledger_v2_app_dev`.`file_complaint` TO 'voltledger_v2_app_dev_consumer'@'localhost';

