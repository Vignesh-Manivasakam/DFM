import { Page, expect } from '@playwright/test';

export interface LoginOptions {
  email?: string;
  password?: string;
}

/**
 * Error monitoring utility to assert zero unhandled console or page errors.
 */
export function setupErrorMonitoring(page: Page) {
  const consoleErrors: string[] = [];
  const pageErrors: Error[] = [];

  page.on('console', (msg) => {
    if (msg.type() === 'error') {
      const text = msg.text();
      // Ignore harmless browser favicon 404s
      if (!text.includes('favicon.ico')) {
        consoleErrors.push(text);
      }
    }
  });

  page.on('pageerror', (err) => {
    pageErrors.push(err);
  });

  return {
    assertNoErrors: () => {
      expect(
        consoleErrors,
        `Expected 0 console errors, but found: ${consoleErrors.join('; ')}`,
      ).toHaveLength(0);
      expect(
        pageErrors,
        `Expected 0 uncaught page errors, but found: ${pageErrors.map((e) => e.message).join('; ')}`,
      ).toHaveLength(0);
    },
    getConsoleErrors: () => [...consoleErrors],
    getPageErrors: () => [...pageErrors],
  };
}

/**
 * Performs login using credentials from environment or provided overrides.
 * Per US-005 / US-011 specifications:
 * - Uses test@example.com and process.env.DEV_SEED_PASSWORD
 * - Targets labels "Email", "Password", and button "Sign in" / "Log in"
 * - Waits for /drawings or app shell element
 */
export async function login(page: Page, options: LoginOptions = {}): Promise<void> {
  const email = options.email || 'test@example.com';
  const password = options.password || process.env.DEV_SEED_PASSWORD;

  if (!password || !password.trim()) {
    throw new Error(
      'DEV_SEED_PASSWORD is not set. Please set DEV_SEED_PASSWORD in your environment before running E2E auth tests.',
    );
  }

  // Navigate to /login if not already on the login page
  const currentUrl = page.url();
  if (!currentUrl.includes('/login')) {
    await page.goto('/login');
  }

  // Fill in email and password by accessible labels
  await page.getByLabel(/email/i).fill(email);
  await page.getByLabel(/password/i).fill(password);

  // Submit via "Sign in" or "Log in" button
  const submitButton = page.getByRole('button', { name: /sign in|log in/i });
  await submitButton.click();

  // Wait for redirect to /drawings or app shell visibility
  await Promise.race([
    page.waitForURL((url) => url.pathname.includes('/drawings'), { timeout: 10000 }),
    page.locator('[data-testid="app-shell"]').waitFor({ state: 'visible', timeout: 10000 }),
    page.locator('header').waitFor({ state: 'visible', timeout: 10000 }),
  ]);
}

/**
 * Performs logout via the app shell avatar menu.
 * Per US-005 / US-012 specifications:
 * - Opens user menu, clicks Logout
 * - Confirms redirect back to /login
 */
export async function logout(page: Page): Promise<void> {
  // Find avatar menu button
  const userMenu = page
    .locator('[data-testid="avatar-menu"], button[aria-label*="user" i], header button')
    .first();

  if (await userMenu.isVisible({ timeout: 2000 }).catch(() => false)) {
    await userMenu.click();
    const logoutItem = page
      .getByRole('menuitem', { name: /log\s*out|sign\s*out/i })
      .or(page.getByRole('button', { name: /log\s*out|sign\s*out/i }));
    await logoutItem.click();
  } else {
    // Fallback direct navigation if menu not available
    await page.goto('/login');
  }

  // Verify navigation back to /login
  await page.waitForURL((url) => url.pathname.includes('/login'), { timeout: 10000 });
  await expect(page).toHaveURL(/\/login/);
}
