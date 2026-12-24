import { beforeEach, describe, expect, it } from 'vitest'
import { useHolds } from './holds'

describe('device reservation requests', () => {
  beforeEach(() => {
    localStorage.clear()
    useHolds().clear()
  })

  it('records a request once and persists only the book id', () => {
    const holds = useHolds()
    expect(holds.has('101519')).toBe(false)

    holds.add('101519')
    expect(holds.has('101519')).toBe(true)
    expect(holds.count.value).toBe(1)
    expect(localStorage.getItem('library.holds.v1')).toBe('["101519"]')

    holds.add('101519')
    expect(holds.count.value).toBe(1)
  })

  it('cancels a request and clears every request', () => {
    const holds = useHolds()
    holds.add('101519')
    holds.add('98677')
    expect(holds.count.value).toBe(2)

    holds.remove('101519')
    expect(holds.has('101519')).toBe(false)
    expect(holds.count.value).toBe(1)

    holds.clear()
    expect(holds.count.value).toBe(0)
    expect(localStorage.getItem('library.holds.v1')).toBe('[]')
  })
})
