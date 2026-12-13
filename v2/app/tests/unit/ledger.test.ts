import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  hashPassword,
  validPassword,
  usernameSchema,
} from '@/server/auth/registry';
import { cutoff } from '@/server/operations/read';
import { recordFilter, reportFilter } from '@/server/operations/filters';
import { execute, publicError } from '@/server/operations/write';

afterEach(() => vi.unstubAllEnvs());

describe('ledger input and service boundaries', () => {
  it('parses bounded pages and refuses non-integer, negative or out-of-range IDs', () => {
    expect(recordFilter.parse({ page: '2', id: '9' })).toMatchObject({
      page: 2,
      id: 9,
    });
    for (const id of ['-7', '3.4', '4294967296', '', NaN])
      expect(recordFilter.safeParse({ id }).success).toBe(false);
    expect(recordFilter.safeParse({ page: '401' }).success).toBe(false);
  });
  it('rejects reversed or invalid reporting periods', () => {
    expect(
      reportFilter.safeParse({ first: '2026-09', last: '2026-12' }).success,
    ).toBe(true);
    expect(
      reportFilter.safeParse({ first: '2026-12', last: '2026-09' }).success,
    ).toBe(false);
    expect(
      reportFilter.safeParse({ first: '2026-00', last: '2026-12' }).success,
    ).toBe(false);
  });
  it('rejects role mismatch before any database command', async () => {
    await expect(
      execute(
        'delete-consumer',
        { id: 1 },
        { role: 'CONSUMER', consumerId: 1, consumerRef: 'TEST' },
      ),
    ).rejects.toMatchObject({ status: 403 });
    await expect(
      execute('file-complaint', {}, { role: 'ADMIN' }),
    ).rejects.toMatchObject({ status: 403 });
  });
  it('rejects decimal overflow, negative and mass-assigned values before querying', async () => {
    const actor = { role: 'ADMIN' } as const;
    for (const amount of ['-2', '1.001', '1e2', '123456789012345.00', '0.00']) {
      await expect(
        execute(
          'post-payment',
          { bill: 1, reference: 'RECEIPT', amount, method: 'UPI' },
          actor,
        ),
      ).rejects.toMatchObject({ status: 400 });
    }
    await expect(
      execute(
        'create-consumer',
        {
          reference: 'REF',
          name: 'Display',
          phone: 'X',
          email: '',
          address: 'Ward',
          owner: 2,
        },
        actor,
      ),
    ).rejects.toMatchObject({ status: 400 });
  });
  it('maps constraints without exposing SQL internals', () => {
    expect(
      publicError({ code: 'ER_DUP_ENTRY', sqlMessage: 'private metadata' }),
    ).toMatchObject({
      status: 409,
      message: 'This reference or record already exists.',
    });
    expect(
      publicError({
        code: 'ER_SIGNAL_EXCEPTION',
        sqlMessage: 'Bill is unavailable to this consumer',
      }).status,
    ).toBe(404);
  });
  it('uses the fixed IST academic reference and rejects impossible dates', () => {
    vi.stubEnv('VOLTLEDGER_DEMO_AS_OF', '2026-12-09');
    expect(cutoff()).toEqual({ date: '2026-12-09', fixed: true });
    vi.stubEnv('VOLTLEDGER_DEMO_AS_OF', '2025-02-29');
    expect(() => cutoff()).toThrow('Invalid demonstration cutoff.');
  });
  it('normalizes usernames and refuses public identity syntax', () => {
    expect(usernameSchema.parse(' Test-Account ')).toBe('test-account');
    expect(usernameSchema.safeParse('invalid@username').success).toBe(false);
  });
  it('checks passwords against randomly salted scrypt records', async () => {
    const pass = 'unit password with suitable length';
    const first = await hashPassword(pass);
    const second = await hashPassword(pass);
    expect(first).not.toBe(second);
    expect(first).not.toContain(pass);
    await expect(validPassword(pass, first)).resolves.toBe(true);
    await expect(
      validPassword('wrong password with length', first),
    ).resolves.toBe(false);
    await expect(validPassword(pass)).resolves.toBe(false);
  }, 10_000);
});
