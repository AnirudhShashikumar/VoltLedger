import { randomBytes } from 'node:crypto';
import { defineConfig } from '@playwright/test';

if (
  process.env.VOLTLEDGER_MODE !== 'test' ||
  process.env.VOLTLEDGER_DB_NAME !== 'voltledger_v2_app_test'
) {
  throw new Error(
    'Live browser tests require the isolated application test profile.',
  );
}
process.env.VOLTLEDGER_TEST_RUN ??= randomBytes(6).toString('hex');

export default defineConfig({
  testDir: './tests/browser-db',
  outputDir: 'test-results/db-browser',
  forbidOnly: true,
  workers: 1,
  timeout: 45_000,
  reporter: [
    ['list'],
    ['json', { outputFile: 'test-results/db-browser.json' }],
  ],
  use: {
    baseURL: 'http://127.0.0.1:4318',
    browserName: 'chromium',
    headless: true,
    viewport: { width: 1360, height: 960 },
  },
  webServer: {
    command: 'npm run start -- --port 4318',
    url: 'http://127.0.0.1:4318',
    reuseExistingServer: false,
  },
});
