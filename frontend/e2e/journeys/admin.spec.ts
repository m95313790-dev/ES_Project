import { expect, test } from '@playwright/test'
import { navigateInApp, signInAsAdmin } from '../fixtures'

/**
 * Journey — Administrator (مدیر سامانه): docs/journeys/admin.md
 * The console is reachable only with an Admin session and every number in it is derived from the
 * catalog, never from fabricated user/loan/fine data.
 *
 * The session is stored in memory only, so the console is navigated through its rail links (and
 * `navigateInApp` for deep links) rather than by reloading the document.
 */
test.describe('Journey — Administrator (مدیر سامانه)', () => {
  test('J-A1: the dev sign-in shortcut lands on the console overview with catalog metrics', async ({
    page,
  }) => {
    await signInAsAdmin(page)

    await expect(page.locator('.admin-console')).toBeVisible()
    await expect(page.getByRole('heading', { level: 1 })).toContainText('سلام،')
    await expect(page.locator('.admin-metric')).toHaveCount(4)
    await expect(page.locator('.admin-metric').first()).toContainText('۵۰')
    await expect(page.locator('.admin-metric').nth(2)).toContainText('۱۲')
    await expect(page.locator('.admin-bars li')).toHaveCount(7)
    await expect(page.locator('.rail-soon li')).toHaveCount(3)
    await expect(page.locator('.admin-note')).toContainText('به API بک‌اند نیاز دارند')
  })

  test('J-A2: the book table lists every title and filters on submit', async ({ page }) => {
    await signInAsAdmin(page)
    await page.locator('.rail-nav a[href="/admin/books"]').click()

    await expect(page).toHaveURL(/\/admin\/books$/)
    await expect(page.locator('.admin-table tbody tr')).toHaveCount(50)
    await expect(page.locator('.admin-toolbar .catalog-count')).toContainText('۵۰ کتاب')

    await page.locator('input[aria-label="جست‌وجوی کتاب در پنل مدیریت"]').fill('کامو')
    await expect(page.locator('.admin-table tbody tr')).toHaveCount(50)

    await page.locator('.admin-toolbar button[type="submit"]').click()
    await expect(page.locator('.admin-table tbody tr')).toHaveCount(1)

    await page.locator('.admin-toolbar .catalog-chip').click()
    await expect(page.locator('.admin-table tbody tr')).toHaveCount(50)
  })

  test('J-A3: the topbar search drives /admin/books through the URL', async ({ page }) => {
    await signInAsAdmin(page)

    const topbarSearch = page.locator('input[aria-label="جست‌وجوی سریع در مدیریت کتاب‌ها"]')
    await topbarSearch.fill('کامو')
    await topbarSearch.press('Enter')

    await expect(page).toHaveURL(/\/admin\/books\?q=/)
    await expect(page.locator('.admin-table tbody tr')).toHaveCount(1)
    await expect(page.locator('.admin-crumb')).toContainText('مدیریت کتاب‌ها')
  })

  test('J-A4: a row opens the read-only admin detail, and an unknown id says so', async ({
    page,
  }) => {
    await signInAsAdmin(page)
    await page.locator('.rail-nav a[href="/admin/books"]').click()
    await page.locator('.admin-table tbody tr').first().locator('a').first().click()

    await expect(page).toHaveURL(/\/admin\/books\/98834$/)
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('کتاب زمستان در مادرید')
    await expect(page.locator('.admin-facts')).toContainText('انتشارات نیماژ')
    await expect(page.locator('a[href="/books/98834"]')).toBeVisible()

    await navigateInApp(page, '/admin/books/unknown')
    await expect(page.getByRole('heading', { name: 'کتاب پیدا نشد' })).toBeVisible()
  })

  test('J-A5: the admin entry appears for the role, and logout closes the console', async ({
    page,
  }) => {
    await signInAsAdmin(page)
    await page.locator('.rail-nav a[href="/dashboard"]').click()
    await expect(page).toHaveURL(/\/dashboard$/)
    await expect(page.locator('.dash-nav a[href="/admin"]')).toBeVisible()

    await page.locator('.dash-nav a[href="/account"]').click()
    await expect(page.locator('.account-badges a[href="/admin"]')).toBeVisible()

    await page.locator('.account-badges a[href="/admin"]').click()
    await expect(page.locator('.admin-console')).toBeVisible()

    await page.locator('.rail-logout').click()
    await expect(page).toHaveURL(/\/login$/)

    await page.goto('/admin')
    await expect(page).toHaveURL(/\/login$/)
  })
})
