import { test, expect, devices } from '@playwright/test';

// BROWSER-001..002: Desktop Chromium/Edge workflows use Chromium engine.
test('BROWSER-001 Chromium desktop public routes', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  await page.goto('/login');
  await expect(page.locator('body')).toBeVisible();
});

test('BROWSER-002 Edge desktop public routes', async ({ page }) => {
  test.skip(!process.env.E2E_EDGE_BIN, 'Set E2E_EDGE_BIN for Edge executable');
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
});

// BROWSER-003..004: Browser-engine differences require explicit projects/binaries.
test('BROWSER-003 Firefox MediaRecorder contract placeholder', async ({ page }) => {
  test.skip(!process.env.E2E_FIREFOX_ENABLED, 'Enable a disposable Firefox browser project');
  await page.goto('/dashboard');
  await expect(page.locator('body')).toBeVisible();
});

test('BROWSER-004 Safari WebM/HeyGen contract placeholder', async ({ page }) => {
  test.skip(!process.env.E2E_SAFARI_ENABLED, 'Enable a disposable WebKit/Safari project');
  await page.goto('/dashboard');
  await expect(page.locator('body')).toBeVisible();
});

// BROWSER-005..006: Mobile browser responsive and microphone behavior.
test('BROWSER-005 Chrome Android viewport', async ({ browser }) => {
  const context = await browser.newContext({ ...devices['Pixel 5'] });
  const page = await context.newPage();
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
  expect(overflow).toBe(false);
  await context.close();
});

test('BROWSER-006 Safari iOS viewport placeholder', async ({ browser }) => {
  test.skip(!process.env.E2E_SAFARI_ENABLED, 'Enable a disposable WebKit iPhone project');
  const context = await browser.newContext({ ...devices['iPhone 13'] });
  const page = await context.newPage();
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  await context.close();
});
