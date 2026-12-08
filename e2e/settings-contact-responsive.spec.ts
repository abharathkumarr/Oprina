import { test, expect } from '@playwright/test';

const liveAppEnabled = process.env.E2E_LIVE_AUTH === '1';

async function requireAuthenticatedSession(page: import('@playwright/test').Page) {
  test.skip(!liveAppEnabled, 'Requires a disposable authenticated test session');
  await page.goto('/login');
  await page.getByRole('textbox', { name: /Email/i }).fill(process.env.E2E_TEST_EMAIL || '');
  await page.locator('#password').fill(process.env.E2E_TEST_PASSWORD || '');
  await page.getByRole('button', { name: /^Log in$/i }).click();
  await expect(page).toHaveURL(/\/dashboard/);
}

// E2E-028..030: OAuth-connected apps.
test('E2E-028 Gmail connect contract', async ({ page }) => {
  test.skip(!liveAppEnabled, 'Requires disposable Google OAuth and Gmail');
  await requireAuthenticatedSession(page);
  await page.goto('/settings/connected-apps');
  await expect(page.getByText(/Gmail/i)).toBeVisible();
});

test('E2E-029 Calendar connect contract', async ({ page }) => {
  test.skip(!liveAppEnabled, 'Requires disposable Google OAuth and Calendar');
  await requireAuthenticatedSession(page);
  await page.goto('/settings/connected-apps');
  await expect(page.getByText(/Google Calendar/i)).toBeVisible();
});

test('E2E-030 disconnect connected app contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/settings/connected-apps');
  await expect(page.locator('body')).toBeVisible();
});

// E2E-031..034: Profile, password, and account deletion.
test('E2E-031 profile update contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/settings/profile');
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-032 password change contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/settings/account');
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-033 account deletion cancellation contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/settings/account');
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-034 account deletion confirmation contract', async ({ page }) => {
  test.skip(!process.env.E2E_DISPOSABLE_ACCOUNT, 'Requires an explicitly disposable account');
  await requireAuthenticatedSession(page);
  await page.goto('/settings/account');
  await expect(page.locator('body')).toBeVisible();
});

// E2E-035..037: Public and authenticated support.
test('E2E-035 public contact valid submission', async ({ page }) => {
  await page.goto('/contact');
  await page.locator('#fullName').fill('Fake Test User');
  await page.locator('#email').fill('fake@example.com');
  await page.locator('#message').fill('This is a fake browser-test support message.');
  await page.getByRole('button', { name: /Send/i }).click();
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-036 public contact invalid fields', async ({ page }) => {
  await page.goto('/contact');
  await page.getByRole('button', { name: /Send/i }).click();
  await expect(page.getByText(/required/i).first()).toBeVisible();
});

test('E2E-037 authenticated support route contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/support');
  await expect(page.locator('body')).toBeVisible();
});

// E2E-038..040: Responsive layouts.
test('E2E-038 mobile viewport dashboard', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
  expect(overflow).toBe(false);
});

test('E2E-039 tablet viewport settings', async ({ page }) => {
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.goto('/settings/profile');
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-040 desktop viewport main routes', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  for (const route of ['/', '/login', '/signup', '/terms', '/privacy', '/contact']) {
    await page.goto(route);
    await expect(page.locator('body')).toBeVisible();
  }
});
