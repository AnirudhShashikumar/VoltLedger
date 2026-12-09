# R3 local MySQL provisioning

Use the existing local Homebrew server. Run the administrator statements in an already authenticated Workbench administrator session. Run ordinary migrations and tests through the dedicated non-root accounts. The disposable R1.1 instance was removed after the probe.

Inspect the target names first. On a first setup both result sets are empty. If any name exists, inspect that object and its grants before adding privileges. The scripts below use escaped schema underscores for `partial_revokes = OFF`. If the server reports `ON`, remove the backslashes in the four `ON` patterns because the server treats schema names literally in that mode.

```sql
SELECT @@GLOBAL.partial_revokes;
SELECT SCHEMA_NAME FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME IN ('voltledger_v2', 'voltledger_v2_test');
SELECT User, Host FROM mysql.user WHERE Host = 'localhost'
AND User IN ('voltledger_v2', 'voltledger_v2_test',
             'voltledger_v2_run', 'voltledger_v2_test_run');
```

For a first setup, run each `CREATE USER` individually and save its returned password only in your local MySQL login-path editor. Clear the local result grid afterward. Keep the results out of terminal transcripts, screenshots, and chat.

```sql
CREATE DATABASE voltledger_v2 CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE DATABASE voltledger_v2_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE USER 'voltledger_v2'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
CREATE USER 'voltledger_v2_test'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
CREATE USER 'voltledger_v2_run'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
CREATE USER 'voltledger_v2_test_run'@'localhost' IDENTIFIED BY RANDOM PASSWORD;

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES, CREATE ROUTINE, EXECUTE
ON `voltledger\_v2`.* TO 'voltledger_v2'@'localhost';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES, CREATE ROUTINE, EXECUTE
ON `voltledger\_v2\_test`.* TO 'voltledger_v2_test'@'localhost';
GRANT SELECT, EXECUTE ON `voltledger\_v2`.* TO 'voltledger_v2_run'@'localhost';
GRANT SELECT, EXECUTE ON `voltledger\_v2\_test`.* TO 'voltledger_v2_test_run'@'localhost';
```

Run these commands in a local terminal. Each `--password` prompts interactively and each argument list contains only an account name and socket path.

```sh
mysql_config_editor set --login-path=voltledger-v2-dev --socket=/tmp/mysql.sock --user=voltledger_v2 --password
mysql_config_editor set --login-path=voltledger-v2-test --socket=/tmp/mysql.sock --user=voltledger_v2_test --password
mysql_config_editor set --login-path=voltledger-v2-dev-run --socket=/tmp/mysql.sock --user=voltledger_v2_run --password
mysql_config_editor set --login-path=voltledger-v2-test-run --socket=/tmp/mysql.sock --user=voltledger_v2_test_run --password
```

The runner verifies the authenticated identity, own-schema visibility, effective grants, and that V1 and the other V2 schema are inaccessible before it applies SQL. The accounts that own the migrations are also the local stored procedure definers. Runtime accounts have schema-level SELECT and EXECUTE, which permit the guarded write paths without direct INSERT, UPDATE or DELETE. Further application role and row-level authorization belong to application integration.
