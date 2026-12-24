import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import BackLink from './BackLink.vue'

const Stub = { template: '<div />' }

async function mountAt(path: string) {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/dashboard', name: 'dashboard', component: Stub },
      { path: '/books/:id', name: 'book-detail', component: Stub },
    ],
  })
  await testRouter.push(path)
  await testRouter.isReady()
  return { wrapper: mount(BackLink, { global: { plugins: [testRouter] } }), testRouter }
}

describe('back link', () => {
  beforeEach(() => {
    window.history.replaceState(null, '')
  })

  it('returns to the previous page when the session has in-app history', async () => {
    window.history.replaceState({ back: '/dashboard' }, '')
    const { wrapper, testRouter } = await mountAt('/books/101519')
    const back = vi.spyOn(testRouter, 'back').mockImplementation(() => {})
    const push = vi.spyOn(testRouter, 'push')

    expect(wrapper.find('button.back-link').text()).toContain('بازگشت')
    await wrapper.find('button.back-link').trigger('click')

    expect(back).toHaveBeenCalledTimes(1)
    expect(push).not.toHaveBeenCalled()
  })

  it('falls back to the catalog when the page was opened directly', async () => {
    const { wrapper, testRouter } = await mountAt('/books/101519')
    const back = vi.spyOn(testRouter, 'back')
    const push = vi.spyOn(testRouter, 'push').mockResolvedValue(undefined)

    await wrapper.find('button.back-link').trigger('click')

    expect(back).not.toHaveBeenCalled()
    expect(push).toHaveBeenCalledWith('/dashboard')
  })

  it('stays out of the catalog home header', async () => {
    const { wrapper } = await mountAt('/dashboard')
    expect(wrapper.find('button.back-link').exists()).toBe(false)
  })
})
