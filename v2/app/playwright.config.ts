import { defineConfig } from '@playwright/test';

const port = 4317;
const baseURL = `http://127.0.0.1:${port}`;

export default defineConfig({
  testDir: './tests/e2e',
  forbidOnly: true,
  workers: 1,
  reporter: [
    ['list'],
    ['json', { outputFile: 'test-results/playwright.json' }],
  ],
  use: { baseURL, browserName: 'chromium', headless: true },
  webServer: {
    command: `npm run start -- --port ${port}`,
    url: baseURL,
    reuseExistingServer: false,
    env: {
      NEXT_TELEMETRY_DISABLED: '1',
      VOLTLEDGER_MODE: 'smoke',
      VOLTLEDGER_DB_ENABLED: 'false',
      VOLTLEDGER_DB_NAME: '',
      VOLTLEDGER_DB_USER: '',
      VOLTLEDGER_DB_PASSWORD: '',
    },
  },
});
