import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { BOOKS } from '../data/books'
import { useAuth } from '../stores/auth'
import { useHolds } from '../stores/holds'
import { useShelf } from '../stores/shelf'
import AccountView from './AccountView.vue'

const Stub = { template: '<div />' }

const fakeResponse = (status: number, body: unknown): Response =>
  ({
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  }) as unknown as Response

async function mountAccount() {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/account', component: AccountView },
      { path: '/books/:id', component: Stub },
      { path: '/dashboard', component: Stub },
      { path: '/shelf', component: Stub },
      { path: '/profile', component: Stub },
      { path: '/login', component: Stub },
      { path: '/signup', component: Stub },
      { path: '/support', component: Stub },
      { path: '/privacy', component: Stub },
    ],
  })
  await testRouter.push('/account')
  await testRouter.isReady()
  return mount(AccountView, { global: { plugins: [testRouter] } })
}

describe('account dashboard', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
    useShelf().clear()
    useHolds().clear()
  })

  it('shows the account, honest loan/hold states, and the privacy link', async () => {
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
          email_verified: true,
          status: 'active',
        })
      }),
    )

    await useAuth().login('member@library.ir', 'DemoPass123!')
    const wrapper = await mountAccount()
    const text = wrapper.text()

    expect(text).toContain('member@library.ir')
    expect(text).toContain('عضو کتابخانه')
    expect(text).toContain('ایمیل تأیید شده')
    expect(text).toContain('امانت‌های من')
    expect(text).toContain('هنوز کتابی امانت نگرفته‌اید')
    expect(text).toContain('رزروهای من')
    expect(text).toContain('هنوز رزروی ثبت نکرده‌اید')
    expect(text).toContain('قفسهٔ شما خالی است')
    expect(wrapper.find('a[href="/privacy"]').exists()).toBe(true)
  })

  it('lists shelf books and suggests books from the same group', async () => {
    useShelf().add('101519')
    useHolds().add('98677')
    const wrapper = await mountAccount()
    const text = wrapper.text()

    expect(text).toContain('کتاب ازدواج دروغین')
    expect(text).toContain('حذف از قفسه')
    expect(text).toContain('پیشنهاد بر اساس قفسهٔ شما')
    const topSuggestion = BOOKS.find(
      (book) => book.group === 'داستان و رمان' && book.id !== '101519',
    )
    expect(text).toContain(topSuggestion!.title)
    expect(
      wrapper.findAll('section[aria-labelledby="suggestions-heading"] .book-card'),
    ).toHaveLength(4)
    expect(text).not.toContain('قفسهٔ شما خالی است')
    const holdsSection = wrapper.find('section[aria-labelledby="holds-heading"]').text()
    expect(holdsSection).toContain(BOOKS.find((book) => book.id === '98677')!.title)
    expect(holdsSection).toContain('لغو رزرو')

    await wrapper.find('button.shelf-remove').trigger('click')
    expect(useShelf().has('101519')).toBe(false)
  })
})
