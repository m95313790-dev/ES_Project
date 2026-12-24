import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { router } from '../router'
import { useAuth } from '../stores/auth'
import DashboardView from './DashboardView.vue'

function mountDashboard() {
  return mount(DashboardView, { global: { plugins: [router] } })
}

describe('catalog dashboard', () => {
  beforeEach(() => {
    vi.unstubAllGlobals()
    useAuth().clear()
  })

  it('lists the sourced books under a search-only band', () => {
    const wrapper = mountDashboard()
    const text = wrapper.text()

    expect(wrapper.find('input[type="search"]').exists()).toBe(true)
    expect(wrapper.find('button.search-submit').text()).toBe('جست‌وجو')
    expect(wrapper.find('header.dash-header').text()).not.toContain('سلام')
    expect(text).not.toContain('دنبال چه کتابی')
    expect(text).toContain('کتاب‌های تازه')
    expect(text).toContain('۵۰ کتاب')
    expect(text).toContain('کتاب ازدواج دروغین')
    expect(text).toContain('کیمبرلی بل')
    expect(text).toContain('تومان')
    expect(wrapper.findAll('.book-card')).toHaveLength(50)
    expect(wrapper.find('header.dash-header').exists()).toBe(true)
  })

  it('searches when the search button is pressed, not while typing', async () => {
    const wrapper = mountDashboard()

    await wrapper.find('input[type="search"]').setValue('کامو')
    expect(wrapper.findAll('.book-card')).toHaveLength(50)

    await wrapper.find('form.catalog-search').trigger('submit')
    expect(wrapper.findAll('.book-card')).toHaveLength(1)
    expect(wrapper.text()).toContain('کتاب بیگانه')
    expect(wrapper.text()).toContain('۱ نتیجه برای «کامو»')

    await wrapper.find('button.search-clear').trigger('click')
    expect(wrapper.findAll('.book-card')).toHaveLength(50)

    const childChip = wrapper
      .findAll('.catalog-chip')
      .find((chip) => chip.text() === 'کودک')
    await childChip!.trigger('click')
    expect(wrapper.findAll('.book-card')).toHaveLength(2)
    expect(wrapper.text()).toContain('تو دختر شگفت انگیزی هستی')
  })

  it('shows the discount shelf and badges from the demo discount data', () => {
    const wrapper = mountDashboard()
    const deals = wrapper.findAll('.deal-card')

    expect(wrapper.text()).toContain('تخفیف‌های ویژه')
    expect(deals).toHaveLength(6)
    expect(deals[0].text()).toContain('تو دختر شگفت انگیزی هستی')
    expect(deals[0].find('.deal-badge').text()).toBe('۳۵٪')
    expect(wrapper.findAll('.book-card .deal-badge')).toHaveLength(12)
    expect(wrapper.find('.book-card .book-price-old').exists()).toBe(true)
  })

  it('hides the curated shelves once a search is applied', async () => {
    const wrapper = mountDashboard()

    await wrapper.find('input[type="search"]').setValue('کامو')
    await wrapper.find('form.catalog-search').trigger('submit')

    expect(wrapper.find('.spotlight').exists()).toBe(false)
    expect(wrapper.findAll('.deal-card')).toHaveLength(0)
  })
})
