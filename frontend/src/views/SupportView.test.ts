import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { describe, expect, it } from 'vitest'
import SupportView from './SupportView.vue'

const Stub = { template: '<div />' }

describe('support page', () => {
  it('answers common questions and explains how to get in touch', async () => {
    const testRouter = createRouter({
      history: createMemoryHistory(),
      routes: [
        { path: '/support', component: SupportView },
        { path: '/dashboard', component: Stub },
        { path: '/shelf', component: Stub },
        { path: '/profile', component: Stub },
        { path: '/login', component: Stub },
        { path: '/signup', component: Stub },
      ],
    })
    await testRouter.push('/support')
    await testRouter.isReady()

    const wrapper = mount(SupportView, { global: { plugins: [testRouter] } })
    const text = wrapper.text()

    expect(text).toContain('سوالی دارید؟')
    expect(text).toContain('پرسش‌های پرتکرار')
    expect(text).toContain('چطور حساب کاربری بسازم؟')
    expect(wrapper.findAll('details')).toHaveLength(5)
    expect(text).toContain('ارتباط با ما')
    expect(text).toContain('به زودی')
  })
})
