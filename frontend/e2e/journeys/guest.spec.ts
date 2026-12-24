import { expect, test } from '@playwright/test'

/**
 * Journey — Guest (بازدیدکننده): docs/journeys/guest.md
 * The catalog and book detail are public; account, shelf data, and admin stay closed.
 */
test.describe('Journey — Guest (بازدیدکننده)', () => {
  test('J-G1: the public catalog renders 50 books with real counts', async ({ page }) => {
    await page.goto('/dashboard')

    await expect(page.getByRole('heading', { level: 1 })).toContainText('یک فضای یکپارچه')
    await expect(page.locator('.book-card')).toHaveCount(50)
    await expect(page.locator('.catalog-count')).toContainText('۵۰ کتاب')
    await expect(page.locator('.hero-stats dd').first()).toHaveText('۵۰')
    await expect(page.locator('.dash-auth-pill a[href="/login"]')).toBeVisible()
    await expect(page.locator('.dash-auth-pill a[href="/signup"]')).toBeVisible()
  })

  test('J-G2: search applies on submit only and the clear control resets it', async ({ page }) => {
    await page.goto('/dashboard')
    const input = page.locator('input[aria-label="جست‌وجوی کتاب"]')

    await input.fill('مادرید')
    await expect(page.locator('.book-card')).toHaveCount(50)

    await page.locator('.catalog-search button[type="submit"]').click()
    await expect(page.locator('.book-card')).toHaveCount(1)
    await expect(page.locator('.catalog-count')).toContainText('۱ نتیجه')

    await page.locator('button[aria-label="پاک کردن عبارت جست‌وجو"]').click()
    await expect(page.locator('.book-card')).toHaveCount(50)
  })

  test('J-G3: a category chip narrows the grid and «همه» restores it', async ({ page }) => {
    await page.goto('/dashboard')

    await page.getByRole('button', { name: 'کودک', exact: true }).click()
    await expect(page.locator('.book-card')).toHaveCount(2)
    await expect(page.getByRole('heading', { name: 'کودک', level: 2 })).toBeVisible()

    await page.getByRole('button', { name: 'همه', exact: true }).click()
    await expect(page.locator('.book-card')).toHaveCount(50)
  })

  test('J-G4: a book detail shows metadata and stores a shelf + reservation request', async ({
    page,
  }) => {
    await page.goto('/books/98834')

    await expect(page.getByRole('heading', { level: 1 })).toHaveText('کتاب زمستان در مادرید')
    await expect(page.locator('.book-facts')).toContainText('انتشارات نیماژ')
    await expect(page.locator('.book-detail-rating')).toContainText('امتیاز')

    await page.locator('.book-actions .shelf-btn').click()
    await expect(page.locator('.book-actions .shelf-btn')).toHaveText('در قفسهٔ من')

    await page.locator('.book-actions .dash-cta').click()
    await expect(page.locator('.book-buy-note[role="status"]')).toContainText('درخواست رزرو')
    await expect(page.locator('.book-actions .dash-cta')).toHaveText('رزرو ثبت شد')
  })

  test('J-G5: the shelf page lists the saved book, survives a reload, and can remove it', async ({
    page,
  }) => {
    await page.goto('/books/98834')
    await page.locator('.book-actions .shelf-btn').click()

    await page.goto('/shelf')
    await expect(page.locator('.shelf-grid .book-title')).toHaveText('کتاب زمستان در مادرید')

    await page.reload()
    await expect(page.locator('.shelf-grid .book-title')).toHaveText('کتاب زمستان در مادرید')

    await page.locator('.shelf-remove').click()
    await expect(page.getByText('قفسهٔ شما خالی است.')).toBeVisible()
  })

  test('J-G6: support is public but the account area requires a session', async ({ page }) => {
    await page.goto('/support')
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('سوالی دارید؟')
    await expect(page.locator('.faq-item')).toHaveCount(5)

    await page.goto('/account')
    await expect(page).toHaveURL(/\/login$/)
    await expect(page.getByRole('heading', { level: 1 })).toContainText('ورود به کتابخانه دیجیتال')
  })
})
