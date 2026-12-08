import { test, expect } from '@playwright/test';

const BASE_URL = process.env.E2E_BASE_URL || 'http://127.0.0.1:5173';

test.use({ baseURL: BASE_URL });

test('public home route loads', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveTitle(/Oprina|Vite/i);
});

test('protected dashboard redirects unauthenticated user', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login/);
});

test('login route is available', async ({ page }) => {
  await page.goto('/login');
  await expect(page.locator('body')).toBeVisible();
});

test('terms route is available', async ({ page }) => {
  await page.goto('/terms');
  await expect(page.locator('body')).toBeVisible();
});

test('privacy route is available', async ({ page }) => {
  await page.goto('/privacy');
  await expect(page.locator('body')).toBeVisible();
});
