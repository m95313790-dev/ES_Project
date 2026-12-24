import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { describe, expect, it } from 'vitest'
import SupportWidget from './SupportWidget.vue'

const Stub = { template: '<div />' }

async function mountAt(path: string) {
  const testRouter = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/dashboard', name: 'dashboard', component: Stub },
      { path: '/support', name: 'support', component: Stub },
    ],
  })
  await testRouter.push(path)
  await testRouter.isReady()
  return mount(SupportWidget, { global: { plugins: [testRouter] } })
}

describe('support widget', () => {
  it('links to the support page from browsing pages', async () => {
    const wrapper = await mountAt('/dashboard')
    const link = wrapper.find('a.support-fab')

    expect(link.attributes('href')).toBe('/support')
    expect(link.text()).toContain('سوالی دارید؟')
  })

  it('is hidden on the support page itself', async () => {
    const wrapper = await mountAt('/support')
    expect(wrapper.find('a.support-fab').exists()).toBe(false)
  })
})
