# Proposed M7.2 MySQL provisioning

**Approval required before execution.** M7.1 validates configuration only. The proposed app targets are approved in principle. The project owner must authorize the following account creation, grants and isolated bootstrap separately. Use the existing Homebrew MySQL 8.4.13 installation or an explicitly approved disposable test server. [Application database plan](DATABASE_INTEGRATION_PLAN.md)

## Exact targets and accounts

| Schema | Installer and R3 procedure definer | Future admin read runtime | Future consumer read runtime |
| --- | --- | --- | --- |
| `voltledger_v2_app_dev` | `voltledger_v2_app_dev_install@localhost` | `voltledger_v2_app_dev_admin@localhost` | `voltledger_v2_app_dev_consumer@localhost` |
| `voltledger_v2_app_test` | `voltledger_v2_app_test_install@localhost` | `voltledger_v2_app_test_admin@localhost` | `voltledger_v2_app_test_consumer@localhost` |

Use separate operator-provisioned, unshared credentials. The owner creates users in an authorized administrative Workbench session, using its credential form, and places the secrets in ignored local configuration or a chosen secret store. M7.2 does not need an identity-provider account, broader direct runtime DML or runtime procedure grants. Approve any later EXECUTE grant per named procedure at the implementing milestone. Use the installer as a protected routine definer so approved R3 writes have the rights their stored bodies require. SELECT/UPDATE support locking reads and UPDATE statements inside those procedures. Installer credentials stay out of the application. [MySQL locking reads](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html)

## Operator setup after approval

1. Verify MySQL version, local socket, `partial_revokes`, the two schema names and six account names. If a name already exists, inspect its ownership and grants before touching it. Any unrecognized or populated environment requires a decision.
2. Create only the approved empty schemas and localhost accounts. With `partial_revokes=OFF`, escape underscores in schema-level GRANT patterns as shown. If it is ON, use literal scope syntax without escapes. Scope each grant to the intended schema and confirm with SHOW GRANTS. [MySQL GRANT syntax](https://dev.mysql.com/doc/refman/8.4/en/grant.html)

```sql
-- Proposal only, after the operator confirms both targets are absent.
CREATE DATABASE voltledger_v2_app_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE DATABASE voltledger_v2_app_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- The operator creates the six named localhost users separately.
GRANT SELECT, INSERT, UPDATE, CREATE, REFERENCES, CREATE ROUTINE, EXECUTE
ON `voltledger\_v2\_app\_dev`.* TO 'voltledger_v2_app_dev_install'@'localhost';
GRANT SELECT, INSERT, UPDATE, CREATE, REFERENCES, CREATE ROUTINE, EXECUTE
ON `voltledger\_v2\_app\_test`.* TO 'voltledger_v2_app_test_install'@'localhost';

GRANT SELECT ON `voltledger\_v2\_app\_dev`.*
TO 'voltledger_v2_app_dev_admin'@'localhost', 'voltledger_v2_app_dev_consumer'@'localhost';
GRANT SELECT ON `voltledger\_v2\_app\_test`.*
TO 'voltledger_v2_app_test_admin'@'localhost', 'voltledger_v2_app_test_consumer'@'localhost';
```

3. Before bootstrap, verify the connection’s server identity (approved version, UUID and transport), `DATABASE()`, `CURRENT_USER()`, default collation, active roles, grant scope and empty catalog. Compare the app target against the closed allowlist before dialing and after authentication. The six protected schemas remain outside the bootstrap and app allowlist.
4. After installer authentication, apply an approved app-only assembly using the exact R3/R4 implementation payload. Adapt only the launch guards to the two named scopes in the separate assembly. The complete R9 assessment script also performs exercise CRUD and temporary index DDL, so the bootstrap uses only the certified schema, routines and seed payload. Compare source hashes, schema structure and all seven canonical row fingerprints. Preserve exact DECIMAL values and UTC settings. [R9 assembly](../evidence/R9_CONSOLIDATED_SQL_VERIFICATION.md)
5. Verify both role credentials have only scoped SELECT for M7.2, denied access to other schema scopes via grant inspection and schema visibility, and no broad grants. Treat automatically granted definer routine privileges as exact-name exceptions only on the installer. Record a read-only canonical snapshot, correct identity/schema/fixture evidence and bounded pool check. Implement only approved read repositories and connectivity. The guard must reject mismatched mode, target, account or server before reads.

Planned BMSIT&M evidence is the actual sandbox target identity, exact grants, matched catalog and seven fingerprints, parameter binding, connection lifecycle and sanitized negative checks. Local operator intervention is necessary for schema/user creation and grant assignment because the application runtime must lack administrative privileges. Shared environment credentials, destructive resets and future write privileges need separate authorization.
