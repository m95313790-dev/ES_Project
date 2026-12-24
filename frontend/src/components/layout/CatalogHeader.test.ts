import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { router } from '../../router'
import { useAuth } from '../../stores/auth'
import CatalogHeader from './CatalogHeader.vue'

const fakeResponse = (status: number, body: unknown): Response =>
  ({
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  }) as unknown as Response

describe('catalog header', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
  })

  it('offers login and signup to guests and no profile/logout', () => {
    const wrapper = mount(CatalogHeader, { global: { plugins: [router] } })
    const text = wrapper.text()

    expect(text).toContain('ورود')
    expect(text).toContain('ثبت‌نام')
    expect(text).not.toContain('خروج')
    expect(text).not.toContain('داشبورد من')
    expect(wrapper.find('.dash-auth-pill a[href="/login"]').exists()).toBe(true)
    expect(wrapper.find('.dash-auth-pill a[href="/signup"]').exists()).toBe(true)
    expect(wrapper.find('nav.dash-nav').text()).not.toContain('پنل مدیر')
  })

  it('links the device shelf from the top navigation for guests and members', () => {
    const wrapper = mount(CatalogHeader, { global: { plugins: [router] } })
    const shelfLink = wrapper
      .findAll('nav.dash-nav a')
      .find((link) => link.text().startsWith('قفسهٔ من'))

    expect(shelfLink?.attributes('href')).toBe('/shelf')
    expect(wrapper.find('nav.dash-nav').text()).toContain('پشتیبانی')
  })

  it('shows the member account and logout once signed in', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => {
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

    await useAuth().login('member@library.ir', 'DemoPass123!')
    const wrapper = mount(CatalogHeader, { global: { plugins: [router] } })
    const text = wrapper.text()

    expect(text).toContain('member@library.ir')
    expect(text).toContain('خروج')
    expect(text).toContain('داشبورد من')
    expect(wrapper.find('.dash-auth-pill').exists()).toBe(false)
  })

  it('links administrators to the separate admin console', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (url: string) => {
        if (url === '/api/v1/auth/login') {
          return fakeResponse(200, {
            access_token: 'access-token-value',
            refresh_token: 'refresh-token-value',
            token_type: 'Bearer',
            expires_in: 3600,
          })
        }
        return fakeResponse(200, {
          id: 'u2',
          email: 'admin@library.ir',
          role: 'Admin',
          email_verified: true,
          status: 'active',
        })
      }),
    )

    await useAuth().login('admin@library.ir', 'DemoPass123!')
    const wrapper = mount(CatalogHeader, { global: { plugins: [router] } })
    const adminLink = wrapper
      .findAll('nav.dash-nav a')
      .find((link) => link.text() === 'پنل مدیر')

    expect(adminLink?.attributes('href')).toBe('/admin')
  })
})
