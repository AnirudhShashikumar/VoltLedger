import type { NextConfig } from 'next';

const config: NextConfig = {
  agentRules: false,
  experimental: { agentUpgrade: false },
  outputFileTracingRoot: __dirname,
  poweredByHeader: false,
  devIndicators: false,
};

export default config;
