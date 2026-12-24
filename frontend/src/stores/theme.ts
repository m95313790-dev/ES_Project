import { ref, watch } from 'vue'

const KEY = 'library.theme.v1'

function stored(): 'dark' | 'light' | null {
  try {
    const value = localStorage.getItem(KEY)
    return value === 'dark' || value === 'light' ? value : null
  } catch {
    return null
  }
}

// Dark is the library default; the preference is persisted per device and applied globally.
const isDark = ref(stored() !== 'light')

watch(
  isDark,
  (dark) => {
    if (typeof document !== 'undefined') {
      document.documentElement.classList.toggle('dark', dark)
    }
    try {
      localStorage.setItem(KEY, dark ? 'dark' : 'light')
    } catch {
      // Ignore storage failures; the theme still applies for this session.
    }
  },
  { immediate: true },
)

export function useTheme() {
  function toggle(): void {
    isDark.value = !isDark.value
  }
  return { isDark, toggle }
}
