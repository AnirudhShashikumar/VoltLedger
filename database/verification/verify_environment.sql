-- D2 read-only preflight for each schema-specific login path.
SET SESSION time_zone = '+00:00';

SELECT VERSION() AS server_version,
       USER() AS connection_identity,
       CURRENT_USER() AS authenticated_account,
       @@GLOBAL.port AS server_port,
       @@GLOBAL.bind_address AS bind_address,
       @@SESSION.default_storage_engine AS storage_engine,
       @@SESSION.sql_mode AS sql_mode,
       @@GLOBAL.character_set_server AS server_character_set,
       @@GLOBAL.collation_server AS server_collation,
       @@SESSION.character_set_connection AS connection_character_set,
       @@SESSION.collation_connection AS connection_collation,
       @@GLOBAL.time_zone AS global_time_zone,
       @@SESSION.time_zone AS session_time_zone,
       @@GLOBAL.system_time_zone AS system_time_zone,
       @@SESSION.transaction_isolation AS transaction_isolation,
       @@SESSION.foreign_key_checks AS foreign_key_checks;

SELECT SCHEMA_NAME, DEFAULT_CHARACTER_SET_NAME, DEFAULT_COLLATION_NAME
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME IN ('voltledger', 'voltledger_dev', 'voltledger_test', 'voltledger_replay')
ORDER BY SCHEMA_NAME;

SELECT TABLE_SCHEMA, TABLE_NAME, TABLE_TYPE, ENGINE
FROM information_schema.TABLES
WHERE TABLE_SCHEMA IN ('voltledger', 'voltledger_dev', 'voltledger_test', 'voltledger_replay')
ORDER BY TABLE_SCHEMA, TABLE_NAME;

SHOW GRANTS FOR CURRENT_USER;
