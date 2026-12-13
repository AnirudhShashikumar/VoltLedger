import 'server-only';

import { z } from 'zod';
import {
  type ApplicationMode,
  validateDatabaseTarget,
} from './database-target';

const environmentSchema = z.object({
  VOLTLEDGER_MODE: z.enum(['smoke', 'development', 'test']).default('smoke'),
  VOLTLEDGER_DB_ENABLED: z.enum(['true', 'false']).default('false'),
  VOLTLEDGER_DB_NAME: z.string().optional(),
  VOLTLEDGER_DB_USER: z.string().optional(),
  VOLTLEDGER_DB_PASSWORD: z.string().optional(),
});

const credentialsSchema = z.object({
  user: z
    .string()
    .regex(/^[a-zA-Z][a-zA-Z0-9_]{0,31}$/)
    .refine((user) => user.toLowerCase() !== 'root'),
  password: z.string().refine((password) => password.trim().length > 0),
});

type ServerEnvironment = {
  mode: ApplicationMode;
  database:
    | { enabled: false }
    | {
        enabled: true;
        name: ReturnType<typeof validateDatabaseTarget>;
        user: string;
        password: string;
      };
};

export function readServerEnvironment(
  source: Readonly<Record<string, string | undefined>> = process.env,
): ServerEnvironment {
  const parsed = environmentSchema.safeParse(source);
  if (!parsed.success) {
    throw new Error('Invalid VoltLedger mode or database enable flag.');
  }

  const {
    VOLTLEDGER_MODE: mode,
    VOLTLEDGER_DB_ENABLED: enabled,
    VOLTLEDGER_DB_NAME: name,
    VOLTLEDGER_DB_USER: user,
    VOLTLEDGER_DB_PASSWORD: password,
  } = parsed.data;

  if (enabled === 'false') {
    if (
      [name, user, password].some(
        (value) => value !== undefined && value !== '',
      )
    ) {
      throw new Error(
        'Clear database settings when VOLTLEDGER_DB_ENABLED is false.',
      );
    }
    return { mode, database: { enabled: false } };
  }

  if (source.NODE_ENV === 'test' && mode !== 'test') {
    throw new Error('Automated database settings require explicit test mode.');
  }

  const target = validateDatabaseTarget(mode, name);
  const credentials = credentialsSchema.safeParse({ user, password });
  if (!credentials.success) {
    throw new Error(
      'Enabled database settings require a valid non-root account and password.',
    );
  }

  return {
    mode,
    database: { enabled: true, name: target, ...credentials.data },
  };
}
