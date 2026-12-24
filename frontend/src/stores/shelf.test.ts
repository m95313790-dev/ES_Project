import { beforeEach, describe, expect, it } from 'vitest'
import { useShelf } from './shelf'

describe('device shelf', () => {
  beforeEach(() => {
    localStorage.clear()
    useShelf().clear()
  })

  it('toggles a book and persists only its id', () => {
    const shelf = useShelf()
    expect(shelf.has('101519')).toBe(false)

    shelf.toggle('101519')
    expect(shelf.has('101519')).toBe(true)
    expect(shelf.count.value).toBe(1)
    expect(localStorage.getItem('library.shelf.v1')).toBe('["101519"]')

    shelf.toggle('101519')
    expect(shelf.has('101519')).toBe(false)
    expect(localStorage.getItem('library.shelf.v1')).toBe('[]')
  })

  it('clears every saved book', () => {
    const shelf = useShelf()
    shelf.add('101519')
    shelf.add('98677')
    expect(shelf.count.value).toBe(2)

    shelf.clear()
    expect(shelf.count.value).toBe(0)
    expect(localStorage.getItem('library.shelf.v1')).toBe('[]')
  })
})
