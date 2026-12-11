# R9 isolated replay provisioning

Use an authenticated MySQL administrator session for this checkpoint. The local server reports MySQL 8.4.13 with `partial_revokes=OFF`. The `voltledger-v2-replay` login path was absent. The existing scoped accounts cannot establish whether the proposed replay database or account already exists on the server.

## Inspect the proposed target

```sql
SELECT @@GLOBAL.partial_revokes;

SELECT SCHEMA_NAME, DEFAULT_CHARACTER_SET_NAME, DEFAULT_COLLATION_NAME
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'voltledger_v2_replay';

SELECT User, Host FROM mysql.user
WHERE User = 'voltledger_v2_replay';

SELECT TABLE_NAME, TABLE_TYPE FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'voltledger_v2_replay';

SELECT ROUTINE_NAME, ROUTINE_TYPE FROM information_schema.ROUTINES
WHERE ROUTINE_SCHEMA = 'voltledger_v2_replay';

SELECT EVENT_NAME FROM information_schema.EVENTS
WHERE EVENT_SCHEMA = 'voltledger_v2_replay';

SELECT TRIGGER_NAME FROM information_schema.TRIGGERS
WHERE TRIGGER_SCHEMA = 'voltledger_v2_replay';
```

If a proposed name already exists, confirm its ownership and scope before using it. An existing schema is eligible only if it is reserved for R9, empty and already has the required character set and collation. Inspect the full grants for any existing account and leave other host variants alone. A nonempty or differently scoped target needs a separately approved name.

## Provision absent objects

Run the schema and user statements only for objects confirmed absent. In Workbench, the account can also be created under **Administration → Users and Privileges** with a password entered locally. If using the SQL form, copy the server-generated password only into the local login-path prompt. Keep that result out of transcripts and screenshots.

```sql
CREATE DATABASE voltledger_v2_replay
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

CREATE USER 'voltledger_v2_replay'@'localhost' IDENTIFIED BY RANDOM PASSWORD;

GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, REFERENCES, INDEX, CREATE ROUTINE, EXECUTE
ON `voltledger\_v2\_replay`.* TO 'voltledger_v2_replay'@'localhost';

SHOW GRANTS FOR 'voltledger_v2_replay'@'localhost';
```

The grant above uses literal underscore escapes for `partial_revokes=OFF`. The expected direct grants are global `USAGE` and the nine listed privileges on the exact replay schema. `INDEX` permits CREATE/DROP INDEX. The script creates no temporary routine requiring `ALTER ROUTINE`. MySQL may automatically grant ALTER ROUTINE on each procedure to its creator after installation. [MySQL 8.4 privileges](https://dev.mysql.com/doc/refman/8.4/en/privileges-provided.html) · [Stored-routine privileges](https://dev.mysql.com/doc/refman/8.4/en/stored-routines-privileges.html)

## Authenticate locally

```sh
/opt/homebrew/opt/mysql@8.4/bin/mysql_config_editor set \
  --login-path=voltledger-v2-replay --socket=/tmp/mysql.sock \
  --user=voltledger_v2_replay --password

/opt/homebrew/opt/mysql@8.4/bin/mysql \
  --no-defaults --login-path=voltledger-v2-replay \
  --protocol=SOCKET --socket=/tmp/mysql.sock --database=voltledger_v2_replay \
  --batch --raw -e 'SELECT DATABASE(), CURRENT_USER(), VERSION();'
```

The expected identity is `voltledger_v2_replay@localhost`, schema `voltledger_v2_replay`, version `8.4.13`. Confirm provisioning and the authentication result before the staged script is replayed. The replay will capture the exact staged bytes and validate the isolated target before any writes.
