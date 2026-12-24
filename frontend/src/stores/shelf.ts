import { computed, ref } from 'vue'

// Only book ids are stored, on this device. The shelf is a UI preference, not account data.
const KEY = 'library.shelf.v1'

function read(): string[] {
  try {
    const raw = localStorage.getItem(KEY)
    if (!raw) return []
    const parsed: unknown = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed.filter((id): id is string => typeof id === 'string') : []
  } catch {
    return []
  }
}

const ids = ref<string[]>(read())

function persist(): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(ids.value))
  } catch {
    // Storage can be unavailable (private mode); the shelf still works for this page view.
  }
}

export function useShelf() {
  const count = computed(() => ids.value.length)
  const has = (id: string): boolean => ids.value.includes(id)

  function add(id: string): void {
    if (has(id)) return
    ids.value = [id, ...ids.value]
    persist()
  }

  function remove(id: string): void {
    ids.value = ids.value.filter((entry) => entry !== id)
    persist()
  }

  function toggle(id: string): void {
    if (has(id)) remove(id)
    else add(id)
  }

  function clear(): void {
    ids.value = []
    persist()
  }

  return { ids, count, has, add, remove, toggle, clear }
}
