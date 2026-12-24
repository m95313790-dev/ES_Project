import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { BOOKS } from '../data/books'
import { useAuth } from '../stores/auth'
import { useHolds } from '../stores/holds'
import { useShelf } from '../stores/shelf'
import ShelfView from './ShelfView.vue'

const Stub = { template: '<div />' }

async function mountShelf() {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/shelf', component: ShelfView },
      { path: '/dashboard', component: Stub },
      { path: '/books/:id', component: Stub },
      { path: '/account', component: Stub },
      { path: '/profile', component: Stub },
      { path: '/login', component: Stub },
      { path: '/signup', component: Stub },
      { path: '/support', component: Stub },
      { path: '/privacy', component: Stub },
    ],
  })
  await testRouter.push('/shelf')
  await testRouter.isReady()
  return mount(ShelfView, { global: { plugins: [testRouter] } })
}

describe('shelf page', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
    useShelf().clear()
    useHolds().clear()
  })

  it('shows honest empty states for the shelf and for reservations', async () => {
    const wrapper = await mountShelf()
    const text = wrapper.text()

    expect(text).toContain('قفسهٔ من')
    expect(text).toContain('قفسهٔ شما خالی است')
    expect(text).toContain('هنوز رزروی ثبت نکرده‌اید')
    expect(wrapper.find('a[href="/privacy"]').exists()).toBe(true)
  })

  it('lists saved books and device reservations with working removal actions', async () => {
    useShelf().add('101519')
    useHolds().add('98677')

    const wrapper = await mountShelf()
    const holdsBook = BOOKS.find((book) => book.id === '98677')!
    const text = wrapper.text()

    expect(text).toContain('کتاب ازدواج دروغین')
    expect(wrapper.find('section[aria-labelledby="holds-heading"]').text()).toContain(holdsBook.title)
    expect(text).toContain('حذف از قفسه')
    expect(text).toContain('لغو رزرو')
    expect(text).not.toContain('قفسهٔ شما خالی است')

    await wrapper.find('button.shelf-remove').trigger('click')
    expect(useShelf().has('101519')).toBe(false)

    await wrapper.find('button.hold-remove').trigger('click')
    expect(useHolds().has('98677')).toBe(false)
  })
})
