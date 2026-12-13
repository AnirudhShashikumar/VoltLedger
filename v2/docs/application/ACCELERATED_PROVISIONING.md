# Application database activation

The local scoped inspection found MySQL 8.4.13 at `/tmp/mysql.sock`, UUID `6cb297b6-f0e0-11f1-822f-5664f18ff82c`, with `partial_revokes=OFF`. The existing scoped login could not see either proposed application schema. Administrator visibility is required to confirm absence. The six protected schemas are excluded.

In your authenticated administrator session, inspect first.

```sql
SELECT VERSION(), @@socket, @@partial_revokes, @@server_uuid;
SELECT SCHEMA_NAME FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME IN ('voltledger_v2_app_dev', 'voltledger_v2_app_test');
SELECT User, Host FROM mysql.user WHERE User IN (
  'voltledger_v2_app_dev_install','voltledger_v2_app_dev_admin','voltledger_v2_app_dev_consumer',
  'voltledger_v2_app_test_install','voltledger_v2_app_test_admin','voltledger_v2_app_test_consumer'
);
```

If absent, use the [exact schema and grant statements](M7_2_DATABASE_PROVISIONING_PLAN.md#operator-setup-after-approval). Create the six localhost accounts in Workbench's local user-account form using unique passwords. Existing targets or accounts need an ownership and emptiness review before reuse. Both target catalogs should be empty after this step. The new delete routine additionally needs DELETE on the **installer/definer** scopes only.

```sql
GRANT DELETE ON `voltledger\_v2\_app\_dev`.* TO 'voltledger_v2_app_dev_install'@'localhost';
GRANT DELETE ON `voltledger\_v2\_app\_test`.* TO 'voltledger_v2_app_test_install'@'localhost';
```

Save all six matching login paths through local prompts. Execute this in a local terminal.

```sh
for mode in dev test; do
  for role in install admin consumer; do
    /opt/homebrew/opt/mysql@8.4/bin/mysql_config_editor set \
      --login-path="voltledger-app-$mode-$role" --socket=/tmp/mysql.sock \
      --user="voltledger_v2_app_${mode}_${role}" --password
  done
done
```

The login path must return its exact schema and localhost identity. Example for development installer.

```sh
/opt/homebrew/opt/mysql@8.4/bin/mysql --no-defaults \
  --login-path=voltledger-app-dev-install --protocol=SOCKET --socket=/tmp/mysql.sock \
  --database=voltledger_v2_app_dev --batch \
  -e 'SELECT DATABASE(), CURRENT_USER(); SHOW TABLES;'
```

Expected identity is `voltledger_v2_app_dev_install@localhost`; SHOW TABLES returns no rows on a fresh setup. The matching app runtime passwords also need to be set locally in the ignored environment file before browser verification. Routine-specific EXECUTE grants come after bootstrap creates the procedures.

## Runtime activation after bootstrap

Both schemas have been bootstrapped and compared with the certified catalog and R4 fingerprints. In your authenticated administrator Workbench session, open and execute [the exact routine-grant SQL](../../app/database/002_operator_runtime_grants.sql). The two installers keep their existing grants. Admin runtime receives only the ten named operations for its schema. Consumer runtime receives only its schema’s `file_complaint`. There are no wildcard routine or runtime DML grants.

In a separate local Terminal window from the repository root, enter only the **four runtime** passwords at the hidden prompts.

```sh
cd /Users/anirudhshashikumar/Documents/Projects/VoltLedger/v2/app
python3 scripts/local.py configure test
python3 scripts/local.py configure development
```

Each command saves an ignored JSON file with mode 0600 in the owner-only `.local` directory. The launcher passes values as process environment variables. The local operator must retain the MySQL login paths for independent bootstrap and grant verification. Installer passwords do not enter the application environment.
