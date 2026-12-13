import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
      'server-only': fileURLToPath(
        new URL('./tests/fixtures/server-only.ts', import.meta.url),
      ),
    },
  },
  test: {
    environment: 'node',
    include:
      process.env.VOLTLEDGER_VERIFY_PROFILE === '1'
        ? ['tests/integration/profile.test.ts']
        : ['tests/unit/**/*.test.ts'],
  },
});
