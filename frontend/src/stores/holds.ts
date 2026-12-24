import { computed, ref } from 'vue'

// Reservation requests wait on this device until the loan service (F-007/F-009) exists.
// Only book ids are stored, on this browser, and nothing is sent to the server.
const KEY = 'library.holds.v1'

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
    // Storage can be unavailable (private mode); the request still works for this page view.
  }
}

export function useHolds() {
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
