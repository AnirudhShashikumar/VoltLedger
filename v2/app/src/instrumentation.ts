export async function register() {
  if (process.env.NEXT_RUNTIME === 'nodejs') {
    const { readServerEnvironment } =
      await import('@/server/config/environment');
    try {
      readServerEnvironment();
    } catch (error) {
      const { writeSync } = await import('node:fs');
      const message =
        error instanceof Error
          ? error.message
          : 'Invalid server configuration.';
      writeSync(2, `VoltLedger configuration error: ${message}\n`);
      process.exit(1);
    }
  }
}
