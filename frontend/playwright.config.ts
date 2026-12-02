import { defineConfig, devices } from '@playwright/test';

/**
 * Playwright E2E configuration for DFM Engineering Review platform.
 * Aligned with US-005 specifications:
 * - baseURL configurable via E2E_BASE_URL (defaults to http://localhost:5173)
 * - Chromium desktop only
 * - webServer not used (dev/CI servers started externally)
 * - retries: 0 locally, 2 on CI
 */
export default defineConfig({
  testDir: './e2e',
  timeout: 30 * 1000,
  expect: {
    timeout: 5000,
  },
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',

  use: {
    baseURL: process.env.E2E_BASE_URL || 'http://localhost:5173',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],

  outputDir: './test-results',
  snapshotDir: './test-snapshots',
});
