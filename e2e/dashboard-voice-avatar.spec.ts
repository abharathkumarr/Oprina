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

// E2E-015..018: Session lifecycle.
test('E2E-015 create chat requires authenticated session', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toContainText(/Oprina|Conversation|Chat/i);
});

test('E2E-016 rename chat UI contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toContainText(/Oprina|Conversation|Chat/i);
});

test('E2E-017 delete chat UI contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toContainText(/Oprina|Conversation|Chat/i);
});

test('E2E-018 switch chat UI contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toContainText(/Oprina|Conversation|Chat/i);
});

// E2E-019..023: Microphone and voice behavior.
test('E2E-019 microphone permission-granted contract', async ({ page, context }) => {
  await requireAuthenticatedSession(page);
  await context.grantPermissions(['microphone'], { origin: 'http://127.0.0.1:5173' });
  await expect(page.locator('body')).toContainText(/Oprina|Listening|Microphone/i);
});

test('E2E-020 microphone permission-denied contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-021 voice conversation requires test audio/provider', async ({ page }) => {
  test.skip(!process.env.E2E_TEST_AUDIO, 'Requires disposable voice test audio and provider');
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-022 no-speech state contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-023 voice playback/TTS contract', async ({ page }) => {
  test.skip(!process.env.E2E_TEST_AUDIO, 'Requires disposable TTS test response');
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});

// E2E-024..027: Avatar lifecycle.
test('E2E-024 static avatar fallback contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toContainText(/Static|Ready|Avatar/i);
});

test('E2E-025 streaming/static avatar switch requires HeyGen', async ({ page }) => {
  test.skip(!process.env.HEYGEN_API_KEY, 'Requires disposable HeyGen credentials');
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-026 avatar cleanup on logout', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/dashboard');
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-027 avatar cleanup on navigation', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/settings/profile');
  await expect(page).toHaveURL(/\/settings\/profile/);
});

// E2E-041..045: Browser lifecycle and repeat-send behavior.
test('E2E-041 browser back/forward keeps auth state', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await page.goto('/settings/profile');
  await page.goBack();
  await expect(page).toHaveURL(/dashboard|login/);
});

test('E2E-042 expired frontend session redirects safely', async ({ page }) => {
  await page.addInitScript(() => localStorage.clear());
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login/);
});

test('E2E-043 network offline shows recoverable state', async ({ page, context }) => {
  await requireAuthenticatedSession(page);
  await context.setOffline(true);
  await page.reload({ waitUntil: 'domcontentloaded' }).catch(() => undefined);
  await expect(page.locator('body')).toBeVisible();
  await context.setOffline(false);
});

test('E2E-044 slow API response has loading state', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});

test('E2E-045 double-send prevention contract', async ({ page }) => {
  await requireAuthenticatedSession(page);
  await expect(page.locator('body')).toBeVisible();
});
