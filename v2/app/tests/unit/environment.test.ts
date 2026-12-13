import { describe, expect, test } from 'vitest';
import { readServerEnvironment } from '@/server/config/environment';

const developmentSettings = {
  VOLTLEDGER_MODE: 'development',
  VOLTLEDGER_DB_ENABLED: 'true',
  VOLTLEDGER_DB_NAME: 'voltledger_v2_app_dev',
  VOLTLEDGER_DB_USER: 'voltledger_test_fixture',
  VOLTLEDGER_DB_PASSWORD: 'synthetic-unit-value',
};

describe('server environment', () => {
  test('defaults to database-free smoke mode and ignores unrelated settings', () => {
    expect(readServerEnvironment({ NODE_ENV: 'production' })).toEqual({
      mode: 'smoke',
      database: { enabled: false },
    });
  });

  test.each(['development', 'test', 'smoke'])(
    'allows explicit disabled %s mode',
    (mode) => {
      expect(
        readServerEnvironment({
          VOLTLEDGER_MODE: mode,
          VOLTLEDGER_DB_ENABLED: 'false',
          VOLTLEDGER_DB_NAME: '',
          VOLTLEDGER_DB_USER: '',
          VOLTLEDGER_DB_PASSWORD: '',
        }),
      ).toEqual({ mode, database: { enabled: false } });
    },
  );

  test('accepts a validated development configuration without connecting', () => {
    expect(readServerEnvironment(developmentSettings)).toEqual({
      mode: 'development',
      database: {
        enabled: true,
        name: 'voltledger_v2_app_dev',
        user: developmentSettings.VOLTLEDGER_DB_USER,
        password: developmentSettings.VOLTLEDGER_DB_PASSWORD,
      },
    });
  });

  test('accepts a validated test configuration without connecting', () => {
    expect(
      readServerEnvironment({
        ...developmentSettings,
        VOLTLEDGER_MODE: 'test',
        VOLTLEDGER_DB_NAME: 'voltledger_v2_app_test',
      }).database,
    ).toMatchObject({ enabled: true, name: 'voltledger_v2_app_test' });
  });

  test.each([
    { VOLTLEDGER_MODE: 'production' },
    { VOLTLEDGER_MODE: 'Development' },
    { VOLTLEDGER_MODE: '' },
    { VOLTLEDGER_DB_ENABLED: '1' },
    { VOLTLEDGER_DB_ENABLED: 'TRUE' },
    { VOLTLEDGER_DB_ENABLED: 'false ' },
  ])('rejects invalid mode or enable flag %j', (source) => {
    expect(() => readServerEnvironment(source)).toThrow(
      'Invalid VoltLedger mode',
    );
  });

  test('leaves the database disabled by default and rejects stray database settings', () => {
    for (const key of [
      'VOLTLEDGER_DB_NAME',
      'VOLTLEDGER_DB_USER',
      'VOLTLEDGER_DB_PASSWORD',
    ]) {
      expect(() => readServerEnvironment({ [key]: 'unexpected' })).toThrow(
        'Clear database settings',
      );
    }
  });

  test('requires an allowlisted name before considering credentials', () => {
    expect(() =>
      readServerEnvironment({
        VOLTLEDGER_MODE: 'development',
        VOLTLEDGER_DB_ENABLED: 'true',
      }),
    ).toThrow('VOLTLEDGER_DB_NAME');
    expect(() =>
      readServerEnvironment({
        ...developmentSettings,
        VOLTLEDGER_DB_NAME: 'VoltLedger_V2_Test',
      }),
    ).toThrow('protected');
  });

  test('rejects cross-environment targets after validation', () => {
    expect(() =>
      readServerEnvironment({
        ...developmentSettings,
        VOLTLEDGER_MODE: 'test',
      }),
    ).toThrow('allowlist');
  });

  test('prevents a test process from enabling the development target', () => {
    expect(() =>
      readServerEnvironment({ ...developmentSettings, NODE_ENV: 'test' }),
    ).toThrow('require explicit test mode');
  });

  test.each([
    { VOLTLEDGER_DB_USER: undefined },
    { VOLTLEDGER_DB_USER: 'ROOT' },
    { VOLTLEDGER_DB_USER: 'user@localhost' },
    { VOLTLEDGER_DB_PASSWORD: undefined },
    { VOLTLEDGER_DB_PASSWORD: '' },
    { VOLTLEDGER_DB_PASSWORD: '   ' },
  ])(
    'rejects an invalid private credential without exposing its value',
    (settings) => {
      expect(() =>
        readServerEnvironment({ ...developmentSettings, ...settings }),
      ).toThrow(
        /^Enabled database settings require a valid non-root account and password\.$/,
      );
    },
  );
});
