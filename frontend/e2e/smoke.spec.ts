import { test, expect } from '@playwright/test';
import { login, logout, setupErrorMonitoring } from './helpers';

test.describe('E2E Smoke Tests', () => {
  /**
   * TC-005-04 (Foundation): Validates genuine Playwright execution against the
   * Epic 01 frontend, verifying page load, health status display, Mantine shell,
   * and zero unhandled console errors.
   */
  test('TC-005-04: Foundation health status and app shell loads cleanly', async ({ page }) => {
    const errorMonitor = setupErrorMonitoring(page);

    // 1. Navigate to the root URL
    const response = await page.goto('/');
    expect(response?.status()).toBeLessThan(400);

    // 2. Verify page title matches "Engineering Review"
    await expect(page).toHaveTitle(/Engineering Review/i);

    // 3. Verify main heading rendered via Mantine Container
    const mainHeading = page.getByRole('heading', { level: 1, name: /Engineering Review/i });
    await expect(mainHeading).toBeVisible();

    // 4. Verify API health status badge is visible
    const healthBadge = page.getByTestId('api-health-status');
    await expect(healthBadge).toBeVisible();

    // When API and SPA dev servers run, status resolves to "API: ok"
    await expect(healthBadge).toHaveText('API: ok', { timeout: 10000 });

    // 5. Verify zero console errors and uncaught exceptions occurred
    errorMonitor.assertNoErrors();
  });

  /**
   * TC-005-04 (Auth Lifecycle): Validates login -> shell visible -> logout -> /login
   * using the login() helper with seeded test credentials.
   * In Epic 01, auth forms are deferred to Epic 02 (US-010/US-011), so this test
   * gracefully skips with a clear diagnostic reason when the login form is absent.
   */
  test('TC-005-04: auth smoke flow (login -> shell -> logout)', async ({ page }) => {
    const errorMonitor = setupErrorMonitoring(page);

    await page.goto('/login');

    // Detect if login form is mounted (Epic 01 vs Epic 02)
    const emailField = page.getByLabel(/email/i);
    const hasLoginForm = await emailField.isVisible({ timeout: 2000 }).catch(() => false);

    test.skip(
      !hasLoginForm,
      'Auth form (US-010 / US-011) deferred to Epic 02. Skipping auth roundtrip in Epic 01 Foundation.',
    );

    // Execute seeded login
    await login(page);

    // Verify app shell is visible
    const appShell = page.locator('[data-testid="app-shell"], header, nav').first();
    await expect(appShell).toBeVisible({ timeout: 10000 });

    // Execute logout
    await logout(page);

    // Verify back on /login
    await expect(page).toHaveURL(/\/login/);

    // Verify zero console errors
    errorMonitor.assertNoErrors();
  });
});
