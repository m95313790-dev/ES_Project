/** UX-only route guard. Backend authorization remains the real security boundary. */

export interface GuardTarget {
  meta: { requiresAuth?: boolean; requiresAdmin?: boolean }
}

export interface AuthSnapshot {
  authenticated: boolean
  isAdmin: boolean
}

export function routeGuard(to: GuardTarget, auth: AuthSnapshot): string | null {
  const needsAuth = to.meta.requiresAuth === true || to.meta.requiresAdmin === true
  if (!needsAuth) return null
  if (!auth.authenticated) return '/login'
  if (to.meta.requiresAdmin === true && !auth.isAdmin) return '/forbidden'
  return null
}
