import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { BOOKS } from '../../data/books'
import { useAuth } from '../../stores/auth'
import AdminHomeView from './AdminHomeView.vue'

const Stub = { template: '<div />' }

async function mountAdminHome() {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin', component: AdminHomeView },
      { path: '/admin/books', component: Stub },
      { path: '/books/:id', component: Stub },
      { path: '/account', component: Stub },
      { path: '/dashboard', component: Stub },
    ],
  })
  await testRouter.push('/admin')
  await testRouter.isReady()
  return mount(AdminHomeView, { global: { plugins: [testRouter] } })
}

describe('admin overview', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
  })

  it('derives its statistics from the real catalog', async () => {
    const wrapper = await mountAdminHome()
    const text = wrapper.text()
    const groupCount = new Set(BOOKS.map((book) => book.group)).size
    const discounted = BOOKS.filter((book) => Boolean(book.discountPercent)).length

    expect(text).toContain('سلام،')
    expect(text).toContain(BOOKS.length.toLocaleString('fa-IR'))
    expect(wrapper.findAll('.admin-metric')).toHaveLength(4)
    expect(wrapper.findAll('.admin-metric.is-dark')).toHaveLength(1)
    expect(wrapper.find('.admin-bar-value').text()).toBe(
      Math.max(...[...new Set(BOOKS.map((book) => book.group))].map(
        (group) => BOOKS.filter((book) => book.group === group).length,
      )).toLocaleString('fa-IR'),
    )
    expect(wrapper.findAll('.admin-bars li')).toHaveLength(groupCount)
    expect(wrapper.findAll('.admin-deals li')).toHaveLength(6)
    expect(wrapper.text()).toContain(`${discounted.toLocaleString('fa-IR')}`)
  })

  it('stays honest about the sections that still need backend APIs', async () => {
    const wrapper = await mountAdminHome()
    const text = wrapper.text()

    expect(text).toContain('F-003')
    expect(text).toContain('به API بک‌اند نیاز دارند')
    expect(text).not.toContain('صف رزرو')
    expect(wrapper.findAll('button')).toHaveLength(0)
  })
})
