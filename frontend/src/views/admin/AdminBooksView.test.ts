import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { BOOKS } from '../../data/books'
import { useAuth } from '../../stores/auth'
import AdminBooksView from './AdminBooksView.vue'

const Stub = { template: '<div />' }

async function mountAdminBooks() {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/admin', component: Stub },
      { path: '/admin/books', component: AdminBooksView },
      { path: '/books/:id', component: Stub },
    ],
  })
  await testRouter.push('/admin/books')
  await testRouter.isReady()
  return mount(AdminBooksView, { global: { plugins: [testRouter] } })
}

describe('admin book table', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
  })

  it('lists every catalog book with its discount and rating', async () => {
    const wrapper = await mountAdminBooks()

    expect(wrapper.findAll('tbody tr')).toHaveLength(BOOKS.length)
    expect(wrapper.text()).toContain('مدیریت کتاب‌ها')
    expect(wrapper.findAll('.admin-table .deal-badge')).toHaveLength(
      BOOKS.filter((book) => Boolean(book.discountPercent)).length,
    )
    expect(wrapper.find('tbody tr a').attributes('href')).toBe(`/admin/books/${BOOKS[0].id}`)
  })

  it('filters only after the search button is pressed', async () => {
    const wrapper = await mountAdminBooks()

    await wrapper.find('input[type="search"]').setValue('کامو')
    expect(wrapper.findAll('tbody tr')).toHaveLength(BOOKS.length)

    await wrapper.find('form.admin-toolbar').trigger('submit')
    expect(wrapper.findAll('tbody tr')).toHaveLength(1)
    expect(wrapper.text()).toContain('کتاب بیگانه')
    expect(wrapper.text()).toContain('۱ نتیجه برای «کامو»')
  })

  it('filters by group and clears the filters', async () => {
    const wrapper = await mountAdminBooks()

    await wrapper.find('select').setValue('کودک')
    expect(wrapper.findAll('tbody tr')).toHaveLength(2)

    await wrapper.find('button.catalog-chip').trigger('click')
    expect(wrapper.findAll('tbody tr')).toHaveLength(BOOKS.length)
  })
})
