import { describe, expect, test } from 'vitest';
import { validateDatabaseTarget } from '@/server/config/database-target';

const protectedNames = [
  'voltledger',
  'voltledger_test',
  'voltledger_replay',
  'voltledger_v2',
  'voltledger_v2_test',
  'voltledger_v2_replay',
];

describe('database target protection', () => {
  test('allows the development target only in development mode', () => {
    expect(validateDatabaseTarget('development', 'voltledger_v2_app_dev')).toBe(
      'voltledger_v2_app_dev',
    );
    expect(() =>
      validateDatabaseTarget('test', 'voltledger_v2_app_dev'),
    ).toThrow('allowlist');
  });

  test('allows the test target only in test mode', () => {
    expect(validateDatabaseTarget('test', 'voltledger_v2_app_test')).toBe(
      'voltledger_v2_app_test',
    );
    expect(() =>
      validateDatabaseTarget('development', 'voltledger_v2_app_test'),
    ).toThrow('allowlist');
  });

  test.each(protectedNames)(
    'rejects %s and alternate capitalization in both modes',
    (name) => {
      for (const mode of ['development', 'test'] as const) {
        expect(() => validateDatabaseTarget(mode, name)).toThrow('protected');
        expect(() => validateDatabaseTarget(mode, name.toUpperCase())).toThrow(
          'protected',
        );
      }
    },
  );

  test.each([
    ' voltledger_v2_app_dev',
    'voltledger_v2_app_dev ',
    'VoltLedger_v2_app_dev',
    'voltledger_v2_app_dev/voltledger',
    'voltledger_v2_app_dev,voltledger',
    '`voltledger_v2_app_dev`',
    'voltledger_v2_app_dev\n',
  ])('rejects malformed and ambiguous name %j', (name) => {
    expect(() => validateDatabaseTarget('development', name)).toThrow(
      'canonical',
    );
  });

  test('rejects an unexpected schema', () => {
    expect(() =>
      validateDatabaseTarget('development', 'voltledger_app_unknown'),
    ).toThrow('allowlist');
  });

  test('rejects missing and empty names', () => {
    expect(() => validateDatabaseTarget('test')).toThrow('required');
    expect(() => validateDatabaseTarget('test', '')).toThrow('required');
  });

  test('rejects a database target in smoke mode', () => {
    expect(() =>
      validateDatabaseTarget('smoke', 'voltledger_v2_app_test'),
    ).toThrow('smoke');
  });
});
