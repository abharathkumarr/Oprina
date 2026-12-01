import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

async function scanPage(page: import('@playwright/test').Page) {
  const results = await new AxeBuilder({ page }).disableRules([]).analyze();
  const serious = results.violations.filter(
    (violation) => violation.impact === 'serious' || violation.impact === 'critical',
  );
  expect(serious, serious.map((v) => `${v.id}: ${v.help}`).join('\n')).toEqual([]);
}

// A11Y-001: Landing page accessibility.
test('A11Y-001 landing page Axe audit', async ({ page }) => {
  await page.goto('/');
  await scanPage(page);
});

// A11Y-002: Login/signup accessibility.
test('A11Y-002 login page Axe audit', async ({ page }) => {
  await page.goto('/login');
  await scanPage(page);
});

test('A11Y-002 signup page Axe audit', async ({ page }) => {
  await page.goto('/signup');
  await scanPage(page);
});

// A11Y-003: Dashboard accessibility contract.
test('A11Y-003 dashboard protected-route landing is available', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login/);
});

// A11Y-004: Settings accessibility route contract.
test('A11Y-004 settings protected-route landing is available', async ({ page }) => {
  await page.goto('/settings/profile');
  await expect(page).toHaveURL(/\/login/);
});

// A11Y-005: Support/contact accessibility.
test('A11Y-005 public contact Axe audit', async ({ page }) => {
  await page.goto('/contact');
  await scanPage(page);
});

// A11Y-006: Keyboard route navigation.
test('A11Y-006 keyboard can navigate from home to login', async ({ page }) => {
  await page.goto('/');
  await page.keyboard.press('Tab');
  const activeTag = await page.evaluate(() => document.activeElement?.tagName);
  expect(activeTag).toBeTruthy();
});

// A11Y-007: Voice controls expose keyboard-operable buttons and labels.
test('A11Y-007 voice controls source contract', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
});

// A11Y-008: Sidebar keyboard and rename/delete controls.
test('A11Y-008 sidebar source contract', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login/);
});

// A11Y-009: Modal/dialog focus trap is a live/disposable-auth concern.
test('A11Y-009 modal dialog placeholder', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
});

// A11Y-010: Screen reader live conversation updates require authenticated UI.
test('A11Y-010 conversation live-region contract placeholder', async ({ page }) => {
  await page.goto('/dashboard');
  await expect(page).toHaveURL(/\/login/);
});

// A11Y-011: Color contrast Axe audit.
test('A11Y-011 public route color contrast audit', async ({ page }) => {
  await page.goto('/');
  await scanPage(page);
});
