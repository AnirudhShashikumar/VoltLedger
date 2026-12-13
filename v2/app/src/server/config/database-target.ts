import 'server-only';

export type ApplicationMode = 'smoke' | 'development' | 'test';

const appDatabaseNames = {
  development: 'voltledger_v2_app_dev',
  test: 'voltledger_v2_app_test',
} as const;

type AppDatabaseName = (typeof appDatabaseNames)[keyof typeof appDatabaseNames];

const protectedDatabaseNames = new Set([
  'voltledger',
  'voltledger_test',
  'voltledger_replay',
  'voltledger_v2',
  'voltledger_v2_test',
  'voltledger_v2_replay',
]);

export function validateDatabaseTarget(
  mode: ApplicationMode,
  name?: string,
): AppDatabaseName {
  if (!name) {
    throw new Error(
      'VOLTLEDGER_DB_NAME is required when database settings are enabled.',
    );
  }

  if (protectedDatabaseNames.has(name.toLowerCase())) {
    throw new Error('The configured database is protected.');
  }

  if (!/^[a-z][a-z0-9_]*$/.test(name)) {
    throw new Error(
      'VOLTLEDGER_DB_NAME must be a canonical lowercase database name.',
    );
  }

  if (mode === 'smoke') {
    throw new Error('Database settings cannot be enabled in smoke mode.');
  }

  const allowedName = appDatabaseNames[mode];
  if (name !== allowedName) {
    throw new Error(
      'The configured database is outside the allowlist for this mode.',
    );
  }

  return allowedName;
}
