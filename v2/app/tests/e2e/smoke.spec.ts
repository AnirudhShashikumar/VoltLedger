import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { expect, test } from '@playwright/test';

test('production smoke page returns HTTP 200 with styles and clean browser logs', async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  const requests: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error') {
      errors.push(message.text());
    }
  });
  page.on('request', (request) => requests.push(request.url()));

  const response = await page.goto('/');
  expect(response?.status()).toBe(200);
  await expect(page).toHaveTitle('VoltLedger | Application workspace');
  await expect(
    page.getByRole('heading', { name: 'Electricity Bill Management System' }),
  ).toBeVisible();
  await expect(page.getByText('VoltLedger', { exact: true })).toBeVisible();
  const status = page.getByText('Application workspace ready');
  await expect(status).toBeVisible();
  await expect(status).toHaveCSS('background-color', 'rgb(239, 246, 255)');
  await expect(
    page.getByText('Database integration is pending.'),
  ).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath('smoke.png') });

  expect(requests.length).toBeGreaterThan(0);
  expect(
    requests.every((url) => new URL(url).origin === new URL(page.url()).origin),
  ).toBe(true);
  expect(errors).toEqual([]);
});

test('smoke page fits a narrow viewport', async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await expect(page.getByText('Application workspace ready')).toBeVisible();
  const fitsViewport = await page.evaluate(
    () => document.documentElement.scrollWidth <= window.innerWidth,
  );
  expect(fitsViewport).toBe(true);
});

test('production startup exits on a protected database target', async () => {
  const start = promisify(execFile);
  await expect(
    start(
      process.execPath,
      [
        'node_modules/next/dist/bin/next',
        'start',
        '--hostname',
        '127.0.0.1',
        '--port',
        '0',
      ],
      {
        timeout: 10_000,
        env: {
          ...process.env,
          NEXT_TELEMETRY_DISABLED: '1',
          VOLTLEDGER_MODE: 'development',
          VOLTLEDGER_DB_ENABLED: 'true',
          VOLTLEDGER_DB_NAME: 'VoltLedger_V2_Replay',
          VOLTLEDGER_DB_USER: '',
          VOLTLEDGER_DB_PASSWORD: '',
        },
      },
    ),
  ).rejects.toMatchObject({
    code: 1,
    stderr: expect.stringContaining('The configured database is protected.'),
  });
});
