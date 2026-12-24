import { beforeEach, describe, expect, it, vi } from 'vitest'
import { useAuth } from './auth'

type Call = { url: string; init?: RequestInit }

const fakeResponse = (status: number, body: unknown): Response =>
  ({
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  }) as unknown as Response

describe('auth store', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    localStorage.clear()
    sessionStorage.clear()
    useAuth().clear()
  })

  it('registers, auto-logs in, and loads the profile in memory only', async () => {
    const calls: Call[] = []
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string, init?: RequestInit) => {
        calls.push({ url, init })
        if (url === '/api/v1/auth/register') {
          return fakeResponse(201, {
            id: 'u1',
            email: 'member@library.ir',
            role: 'Member',
            email_verified: false,
          })
        }
        if (url === '/api/v1/auth/login') {
          return fakeResponse(200, {
            access_token: 'access-token-value',
            refresh_token: 'refresh-token-value',
            token_type: 'Bearer',
            expires_in: 3600,
          })
        }
        return fakeResponse(200, {
          id: 'u1',
          email: 'member@library.ir',
          role: 'Member',
          email_verified: false,
          status: 'active',
        })
      }),
    )

    const auth = useAuth()
    await auth.register('member@library.ir', 'DemoPass123!')

    expect(calls.map((call) => call.url)).toEqual([
      '/api/v1/auth/register',
      '/api/v1/auth/login',
      '/api/v1/auth/me',
    ])
    expect(auth.isAuthenticated.value).toBe(true)
    expect(auth.user.value?.email).toBe('member@library.ir')
    expect(auth.user.value?.role).toBe('Member')
    expect(localStorage.length).toBe(0)
    expect(sessionStorage.length).toBe(0)
  })

  it('revokes the session with a bearer call and clears the in-memory state on logout', async () => {
    const calls: Call[] = []
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string, init?: RequestInit) => {
        calls.push({ url, init })
        if (url === '/api/v1/auth/login') {
          return fakeResponse(200, {
            access_token: 'access-token-value',
            refresh_token: 'refresh-token-value',
            token_type: 'Bearer',
            expires_in: 3600,
          })
        }
        if (url === '/api/v1/auth/logout') {
          return fakeResponse(204, null)
        }
        return fakeResponse(200, {
          id: 'u1',
          email: 'member@library.ir',
          role: 'Member',
          email_verified: false,
          status: 'active',
        })
      }),
    )

    const auth = useAuth()
    await auth.login('member@library.ir', 'DemoPass123!')
    await auth.logout()

    const logoutCall = calls.find((call) => call.url === '/api/v1/auth/logout')
    expect(logoutCall?.init?.method).toBe('POST')
    expect((logoutCall?.init?.headers as Record<string, string>).Authorization).toBe(
      'Bearer access-token-value',
    )
    expect(auth.isAuthenticated.value).toBe(false)
    expect(auth.user.value).toBeNull()
  })

  it('surfaces a Persian error and keeps the form usable after bad credentials', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        fakeResponse(401, {
          error: { code: 'invalid_credentials', message: 'Invalid email or password.' },
        }),
      ),
    )

    const auth = useAuth()
    await expect(auth.login('member@library.ir', 'WrongPassword1')).rejects.toThrow(
      'ایمیل یا رمز عبور اشتباه است.',
    )
    expect(auth.error.value).toBe('ایمیل یا رمز عبور اشتباه است.')
    expect(auth.isAuthenticated.value).toBe(false)
    expect(auth.loading.value).toBe(false)
  })
})
