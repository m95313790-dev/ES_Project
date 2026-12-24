import type { Page } from '@playwright/test'

/** Accounts used by the role journeys. The member is seeded through the public API on first run. */
export const MEMBER = { email: 'e2e.member@library.local', password: 'E2eMember12345!' }

const API_BASE = 'http://127.0.0.1:8000'

/**
 * Make sure the E2E member account exists.
 *
 * Registration is not re-run blindly: an existing account would answer 409 and hide a password
 * mismatch. Login first, register only when the account is absent, and fail loudly otherwise.
 */
export async function ensureMemberAccount(): Promise<void> {
  const headers = { 'content-type': 'application/json' }
  const body = JSON.stringify(MEMBER)

  const login = await fetch(`${API_BASE}/api/v1/auth/login`, { method: 'POST', headers, body })
  if (login.ok) return

  const register = await fetch(`${API_BASE}/api/v1/auth/register`, { method: 'POST', headers, body })
  if (register.ok) return

  throw new Error(
    `Could not prepare the E2E member account ${MEMBER.email} ` +
      `(register answered ${register.status}: ${await register.text()}). ` +
      'Delete that row from identity_user in library_dev.db, or update MEMBER in ' +
      'frontend/e2e/fixtures.ts to match the stored password.',
  )
}

/** Sign in through the real form and wait for the catalog. */
export async function signIn(page: Page, credentials = MEMBER): Promise<void> {
  await page.goto('/login')
  await page.locator('#field-email').fill(credentials.email)
  await page.locator('#field-password').fill(credentials.password)
  await page.locator('form button[type="submit"]').click()
  await page.waitForURL('**/dashboard')
}

/**
 * Move to another route without a document reload.
 *
 * The auth session lives in memory only, so `page.goto()` would sign the user out and a guarded route
 * could not be reached at all. This keeps the SPA session and mirrors an in-app navigation; real
 * links are still preferred wherever the UI offers one.
 */
export async function navigateInApp(page: Page, path: string): Promise<void> {
  await page.evaluate(async (target) => {
    interface RouterLike {
      push: (to: string) => Promise<unknown>
    }
    const host = document.querySelector('#app') as
      | (Element & { __vue_app__?: { config: { globalProperties: Record<string, unknown> } } })
      | null
    const router = host?.__vue_app__?.config.globalProperties.$router as RouterLike | undefined
    if (!router) throw new Error('Vue router is not reachable from #app.__vue_app__')
    await router.push(target)
  }, path)
}

/** Use the development-only admin shortcut on the sign-in page. */
export async function signInAsAdmin(page: Page): Promise<void> {
  await page.goto('/login')
  await page.getByRole('button', { name: 'ورود به پنل مدیریت' }).click()
  await page.waitForURL('**/admin')
}
