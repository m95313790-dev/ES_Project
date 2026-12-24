import { expect, test } from '@playwright/test'
import { MEMBER, ensureMemberAccount, navigateInApp, signIn } from '../fixtures'

/**
 * Journey — Member (عضو کتابخانه): docs/journeys/member.md
 * Real account, real session: signing in, the member dashboard, device shelf/hold requests,
 * the admin boundary, logout, and self-service registration.
 *
 * The session is stored in memory only, so every step after sign-in navigates through the app (links
 * or `navigateInApp`) instead of reloading the document.
 */
test.describe('Journey — Member (عضو کتابخانه)', () => {
  test.beforeAll(ensureMemberAccount)

  test('J-M1: signing in opens the catalog with the account chip and no admin entry', async ({
    page,
  }) => {
    await signIn(page)

    await expect(page).toHaveURL(/\/dashboard$/)
    await expect(page.locator('.dash-email')).toHaveText(MEMBER.email)
    await expect(page.locator('.dash-logout')).toBeVisible()
    await expect(page.locator('.dash-nav a[href="/account"]')).toBeVisible()
    await expect(page.locator('.dash-nav a[href="/admin"]')).toHaveCount(0)
  })

  test('J-M2: the member dashboard keeps honest empty loan and hold states', async ({ page }) => {
    await signIn(page)
    await page.locator('.dash-nav a[href="/account"]').click()

    await expect(page).toHaveURL(/\/account$/)
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(MEMBER.email)
    await expect(page.locator('.account-badges')).toContainText('عضو کتابخانه')
    await expect(page.getByRole('heading', { name: 'امانت‌های من', level: 2 })).toBeVisible()
    await expect(page.getByText('هنوز کتابی امانت نگرفته‌اید.')).toBeVisible()
    await expect(page.getByText('هنوز رزروی ثبت نکرده‌اید.')).toBeVisible()
    await expect(page.locator('a[href="/admin"]')).toHaveCount(0)
  })

  test('J-M3: a shelf item and a reservation request round-trip through the account page', async ({
    page,
  }) => {
    await signIn(page)
    await page.locator('a[href="/books/98834"]').first().click()

    await expect(page).toHaveURL(/\/books\/98834$/)
    await page.locator('.book-actions .shelf-btn').click()
    await page.locator('.book-actions .dash-cta').click()

    await page.locator('.dash-nav a[href="/account"]').click()
    await expect(page).toHaveURL(/\/account$/)
    await expect(page.locator('.shelf-grid .book-title')).toHaveText('کتاب زمستان در مادرید')
    await expect(page.locator('.holds-list')).toContainText('کتاب زمستان در مادرید')

    await page.locator('.hold-remove').click()
    await expect(page.getByText('هنوز رزروی ثبت نکرده‌اید.')).toBeVisible()
  })

  test('J-M4: a member is redirected from the admin console to /forbidden', async ({ page }) => {
    await signIn(page)
    await navigateInApp(page, '/admin')

    await expect(page).toHaveURL(/\/forbidden$/)
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('دسترسی مجاز نیست')
  })

  test('J-M5: logout ends the session and guarded pages bounce back to /login', async ({
    page,
  }) => {
    await signIn(page)
    await page.locator('.dash-logout').click()

    await expect(page).toHaveURL(/\/login$/)
    await expect(page.locator('.dash-email')).toHaveCount(0)

    await page.goto('/account')
    await expect(page).toHaveURL(/\/login$/)
  })

  test('J-M6: self-service registration creates a member session', async ({ page }) => {
    const email = `e2e.signup.${Date.now()}@library.local`

    await page.goto('/signup')
    await page.locator('#field-signup-email').fill(email)
    await page.locator('#field-signup-password').fill('E2eSignup12345!')
    await page.locator('#field-signup-confirm').fill('E2eSignup12345!')
    await page.locator('form button[type="submit"]').click()

    await page.waitForURL('**/dashboard', { timeout: 30_000 })
    await expect(page.locator('.dash-email')).toHaveText(email)
  })
})
