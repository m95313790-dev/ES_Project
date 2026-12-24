import { describe, expect, it } from 'vitest'
import { routeGuard } from './guards'

describe('client-side route guard (UX only)', () => {
  it('allows public routes for anyone', () => {
    expect(routeGuard({ meta: {} }, { authenticated: false, isAdmin: false })).toBeNull()
  })

  it('redirects guests to login', () => {
    expect(routeGuard({ meta: { requiresAuth: true } }, { authenticated: false, isAdmin: false })).toBe(
      '/login',
    )
  })

  it('shows access denied for the wrong role', () => {
    expect(
      routeGuard({ meta: { requiresAdmin: true } }, { authenticated: true, isAdmin: false }),
    ).toBe('/forbidden')
  })

  it('allows an admin into the admin shell', () => {
    expect(
      routeGuard({ meta: { requiresAdmin: true } }, { authenticated: true, isAdmin: true }),
    ).toBeNull()
  })
})
