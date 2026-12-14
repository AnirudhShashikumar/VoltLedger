import { expect, it } from 'vitest';
import { csvCell, toCsv } from '@/lib/csv';
import { rupees } from '@/lib/money';
import { simulationInput } from '@/server/operations/preview';

it('formats Indian grouping and preserves every stored digit', () => {
  expect(rupees('98765432101234.95')).toBe('₹9,87,65,43,21,01,234.95');
  expect(rupees('4.6500')).toBe('₹4.6500');
});

it('preserves CSV delimiters and suppresses leading formula operators', () => {
  expect(csvCell('=SUM(A1)')).toBe('"\'=SUM(A1)"');
  expect(csvCell('  +2')).toBe('"\'  +2"');
  expect(toCsv(['Name'], [['A "quoted", name']])).toBe(
    '"Name"\r\n"A ""quoted"", name"\r\n',
  );
});

it('limits estimates to SQL DECIMAL precision and valid billing months', () => {
  expect(
    simulationInput.safeParse({ month: '2026-10', usage: '125.125' }).success,
  ).toBe(true);
  for (const usage of ['-1', '10.1234', '1000000000.00', '1e3'])
    expect(simulationInput.safeParse({ month: '2026-10', usage }).success).toBe(
      false,
    );
  expect(
    simulationInput.safeParse({ month: '2026-13', usage: '1' }).success,
  ).toBe(false);
});
