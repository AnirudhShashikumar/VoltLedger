import { expect, test } from 'vitest';
import {
  billBreakdown,
  dashboard,
  list,
  reports,
} from '@/server/operations/read';
import { rows } from '@/server/db/client';

test('both runtime mysql2 identities authenticate against the selected schema', async () => {
  const scope = process.env.VOLTLEDGER_DB_NAME;
  const admin = await rows('ADMIN', 'SELECT CURRENT_USER() AS account');
  const consumer = await rows('CONSUMER', 'SELECT CURRENT_USER() AS account');
  expect(admin[0]?.account).toBe(scope + '_admin@localhost');
  expect(consumer[0]?.account).toBe(scope + '_consumer@localhost');
});

test('releases checked-out connections after errors and reuses a bounded pool', async () => {
  await expect(
    rows('ADMIN', 'SELECT CAST("invalid" AS JSON) AS probe'),
  ).rejects.toBeDefined();
  const results = await Promise.all(
    Array.from({ length: 10 }, () =>
      rows('ADMIN', 'SELECT CONNECTION_ID() AS id'),
    ),
  );
  const ids = new Set(results.map((result) => result[0]?.id));
  expect(ids.has(undefined)).toBe(false);
  expect(ids.size).toBeGreaterThanOrEqual(1);
  expect(ids.size).toBeLessThanOrEqual(4);
});

test('repository preserves exact monetary results and consumer ownership', async () => {
  const actor = { role: 'ADMIN' } as const;
  const consumer = {
    role: 'CONSUMER',
    consumerId: 1,
    consumerRef: 'VL-R4-C001',
  } as const;
  const data = await dashboard(actor);
  if (process.env.VOLTLEDGER_DEMO_AS_OF === '2026-12-09') {
    expect(data.summary).toMatchObject({
      billed: '71812.43',
      paid: '44104.63',
      outstanding: '27707.80',
      usage_kwh: '14990.128',
      collection_efficiency: '61.4164',
    });
  }
  const own = await list('bills', consumer);
  expect(own.length).toBeGreaterThan(0);
  expect(own.every((row) => Number(row.owner) === 1)).toBe(true);
  await expect(list('bills', consumer, { id: 2 })).resolves.toEqual([]);
  await expect(billBreakdown(consumer, 2)).resolves.toEqual([]);
  const bands = await billBreakdown(actor, 2);
  expect(bands.length).toBe(4);
  expect(bands.every((band) => Number(band.reconciles) === 1)).toBe(true);
  const report = await reports(actor, '2026-09', '2026-12');
  expect(report.periods.length).toBeGreaterThan(0);
});
