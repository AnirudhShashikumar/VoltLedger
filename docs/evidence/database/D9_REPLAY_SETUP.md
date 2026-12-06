# Provision the isolated D9 replay target

The configured `voltledger-d9-replay` path authenticated to `voltledger_replay` as `voltledger_replay@localhost`. D9 verified an empty target and completed the replay. The following provisioning steps document the workflow for a fresh isolated target. [Actual replay evidence and supported execution workflow](D9_FINAL_SUBMISSION_AUDIT.md)

1. In your local MySQL administrative session, inspect only the requested schema and account names.

   ```sql
   SELECT SCHEMA_NAME
   FROM information_schema.SCHEMATA
   WHERE SCHEMA_NAME = 'voltledger_replay';

   SELECT User, Host
   FROM mysql.user
   WHERE User = 'voltledger_replay';

   SELECT TABLE_NAME, TABLE_TYPE
   FROM information_schema.TABLES
   WHERE TABLE_SCHEMA = 'voltledger_replay';
   ```

2. If the schema is absent, create it. If it exists, use it only after confirming it is empty and reserved for this replay. Leave existing objects in place and report any conflicts.

   ```sql
   CREATE DATABASE voltledger_replay
     CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
   ```

3. If the account is absent, use MySQL Workbench **Administration → User Accounts** to create `voltledger_replay` with host `localhost` and standard MySQL authentication. Enter a strong password in the local password fields and apply. For an existing account, first confirm that it is the dedicated replay identity and review its grants. Leave other accounts and host variants alone.

4. In the local administrative SQL session, grant the following privileges to the dedicated account. The escape makes the underscore literal on this server, where `partial_revokes` is off.

   ```sql
   GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX, REFERENCES
     ON `voltledger\_replay`.* TO 'voltledger_replay'@'localhost';

   SHOW GRANTS FOR 'voltledger_replay'@'localhost';
   ```

   Expect only global `USAGE` and the above privileges on the exact replay schema. [MySQL database grants](https://dev.mysql.com/doc/refman/8.4/en/grant.html)

5. In a local terminal, save the replay login path. The utility prompts for the password locally.

   ```sh
   mysql_config_editor set --login-path=voltledger-d9-replay \
     --user=voltledger_replay --socket=/tmp/mysql.sock --password
   mysql --login-path=voltledger-d9-replay --database=voltledger_replay \
     --batch -e 'SELECT DATABASE(), CURRENT_USER();'
   ```

Before executing the staged SQL, verify the account grants and confirm a zero object count. The completed `voltledger_replay` schema now holds the verified D9 fixture. [Replay transcript](D9_REPLAY_EXECUTION.tsv)
