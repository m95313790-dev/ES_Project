import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { useAuth } from '../stores/auth'
import { useHolds } from '../stores/holds'
import { useShelf } from '../stores/shelf'
import BookDetailView from './BookDetailView.vue'

async function mountAt(path: string) {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/books/:id', component: BookDetailView },
      { path: '/dashboard', component: { template: '<div />' } },
      { path: '/shelf', component: { template: '<div />' } },
      { path: '/account', component: { template: '<div />' } },
      { path: '/profile', component: { template: '<div />' } },
      { path: '/login', component: { template: '<div />' } },
      { path: '/signup', component: { template: '<div />' } },
      { path: '/support', component: { template: '<div />' } },
      { path: '/privacy', component: { template: '<div />' } },
    ],
  })
  await testRouter.push(path)
  await testRouter.isReady()
  return mount(BookDetailView, { global: { plugins: [testRouter] } })
}

describe('book detail', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
    useShelf().clear()
    useHolds().clear()
  })

  it('shows the sourced metadata and an enabled reserve action', async () => {
    const wrapper = await mountAt('/books/101519')
    const text = wrapper.text()

    expect(text).toContain('کتاب ازدواج دروغین')
    expect(text).toContain('کیمبرلی بل')
    expect(text).toContain('نشر قطره')
    expect(text).toContain('9786222018474')
    expect(text).toContain('۳۶۲')
    expect(text).toContain('۱۲۸٬۰۰۰ تومان')
    expect(text).toContain('از کتابراه')
    const reserve = wrapper.find('button.dash-cta')
    expect(reserve.text()).toBe('رزرو کتاب')
    expect(reserve.attributes('disabled')).toBeUndefined()
  })

  it('records a reservation request on this device', async () => {
    const wrapper = await mountAt('/books/101519')
    const reserve = wrapper.find('button.dash-cta')

    await reserve.trigger('click')
    expect(reserve.text()).toBe('رزرو ثبت شد')
    expect(reserve.attributes('aria-pressed')).toBe('true')
    expect(useHolds().has('101519')).toBe(true)
    expect(localStorage.getItem('library.holds.v1')).toContain('101519')
    expect(wrapper.text()).toContain('درخواست رزرو شما روی همین مرورگر ذخیره شد')

    await reserve.trigger('click')
    expect(reserve.text()).toBe('رزرو کتاب')
    expect(useHolds().has('101519')).toBe(false)
  })

  it('adds the book to the device shelf and copies a citation', async () => {
    const writeText = vi.fn().mockResolvedValue(undefined)
    vi.stubGlobal('navigator', { clipboard: { writeText } })

    const wrapper = await mountAt('/books/101519')
    const shelfButton = wrapper.find('button.shelf-btn')

    expect(shelfButton.text()).toBe('افزودن به قفسهٔ من')
    await shelfButton.trigger('click')
    expect(shelfButton.text()).toBe('در قفسهٔ من')
    expect(shelfButton.attributes('aria-pressed')).toBe('true')
    expect(localStorage.getItem('library.shelf.v1')).toContain('101519')

    await wrapper.findAll('.citation-actions button')[0].trigger('click')
    expect(writeText).toHaveBeenCalledTimes(1)
    expect(String(writeText.mock.calls[0][0])).toContain('کتاب ازدواج دروغین')
    expect(wrapper.text()).toContain('استناد APA کپی شد.')
  })

  it('explains when the id is not in the demo catalog', async () => {
    const wrapper = await mountAt('/books/000000')
    expect(wrapper.text()).toContain('کتاب پیدا نشد')
    expect(wrapper.find('.book-detail').exists()).toBe(false)
  })
})
