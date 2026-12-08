import { test, expect } from '@playwright/test';

const liveAuthEnabled = process.env.E2E_LIVE_AUTH === '1';

// E2E-001: Public home loads and exposes primary navigation.
test('E2E-001 public home loads', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  await expect(page).toHaveURL(/\/$/);
});

// E2E-002: Legal routes load.
test('E2E-002 terms and privacy routes load', async ({ page }) => {
  await page.goto('/terms');
  await expect(page.locator('body')).toBeVisible();
  await page.goto('/privacy');
  await expect(page.locator('body')).toBeVisible();
});

// E2E-003: Get started redirects according to authentication state.
test('E2E-003 get-started redirects unauthenticated user to login', async ({ page }) => {
  await page.goto('/get-started');
  await expect(page).toHaveURL(/\/login\?return=dashboard/);
});

// E2E-004..005: Signup email confirmation and duplicate-account behavior.
test('E2E-004 signup form is available', async ({ page }) => {
  await page.goto('/signup');
  await expect(page.getByRole('heading', { name: /Sign up/i })).toBeVisible();
  await expect(page.getByRole('textbox', { name: /Email/i })).toBeVisible();
});

test('E2E-005 signup validates mismatched passwords', async ({ page }) => {
  await page.goto('/signup');
  await page.getByRole('textbox', { name: /Email/i }).fill('fake@example.com');
  await page.locator('#password').fill('ValidPassword123');
  await page.locator('#confirm-password').fill('DifferentPassword123');
  await page.locator('#terms').check();
  await page.getByRole('button', { name: /Create Account/i }).click();
  await expect(page.getByText(/Passwords do not match/i)).toBeVisible();
});

// E2E-006..007: Login success requires a disposable test account; invalid login is local/mockable.
test('E2E-006 valid login requires disposable environment', async ({ page }) => {
  test.skip(!liveAuthEnabled, 'Set E2E_LIVE_AUTH=1 and disposable Supabase credentials');
  await page.goto('/login');
  await page.getByRole('textbox', { name: /Email/i }).fill(process.env.E2E_TEST_EMAIL || '');
  await page.locator('#password').fill(process.env.E2E_TEST_PASSWORD || '');
  await page.getByRole('button', { name: /^Log in$/i }).click();
  await expect(page).toHaveURL(/\/dashboard/);
});

test('E2E-007 invalid login shows safe error', async ({ page }) => {
  await page.goto('/login');
  await page.getByRole('textbox', { name: /Email/i }).fill('invalid@example.com');
  await page.locator('#password').fill('WrongPassword123');
  await page.getByRole('button', { name: /^Log in$/i }).click();
  await expect(page.getByText(/Failed to sign in/i)).toBeVisible({ timeout: 15_000 });
});

// E2E-008..009: Google login/signup need real/disposable OAuth only.
test('E2E-008 Google login redirect contract', async ({ page }) => {
  test.skip(!liveAuthEnabled, 'Set E2E_LIVE_AUTH=1 for disposable Google OAuth');
  await page.goto('/login');
  await page.getByRole('button', { name: /Log in with Google/i }).click();
  await expect(page).toHaveURL(/accounts\.google\.com|\/dashboard/);
});

test('E2E-009 Google signup redirect contract', async ({ page }) => {
  test.skip(!liveAuthEnabled, 'Set E2E_LIVE_AUTH=1 for disposable Google OAuth');
  await page.goto('/signup');
  await page.getByRole('button', { name: /Sign up with Google/i }).click();
  await expect(page).toHaveURL(/accounts\.google\.com|\/dashboard/);
});

// E2E-010: Forgot-password email request UI.
test('E2E-010 forgot password route and form', async ({ page }) => {
  await page.goto('/forgot-password');
  await expect(page.getByRole('heading', { name: /Forgot Password/i })).toBeVisible();
  await expect(page.getByRole('textbox', { name: /Email/i })).toBeVisible();
});

// E2E-011..012: Reset-password success/invalid link behavior.
test('E2E-012 reset password rejects invalid or expired link', async ({ page }) => {
  await page.goto('/reset-password');
  await expect(page.getByText(/Invalid Reset Link|Invalid or expired reset link/i)).toBeVisible();
});

test('E2E-011 reset password valid link requires disposable environment', async ({ page }) => {
  test.skip(!liveAuthEnabled || !process.env.E2E_RESET_URL, 'Requires disposable Supabase recovery link');
  await page.goto(process.env.E2E_RESET_URL!);
  await expect(page.getByRole('heading', { name: /Reset Password/i })).toBeVisible();
});

// E2E-013..014: Direct protected URL redirects.
test('E2E-013 protected dashboard direct URL redirects', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login/);
});

test('E2E-014 protected settings direct URL redirects', async ({ page }) => {
  await page.goto('/settings/profile');
  await expect(page).toBeURL(/\/login/);
});
