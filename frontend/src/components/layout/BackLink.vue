<template>
  <button v-if="visible" type="button" class="back-link" title="بازگشت به صفحهٔ قبل" @click="goBack">
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2.2"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="M9 6l6 6-6 6" />
    </svg>
    <span>بازگشت</span>
  </button>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const HOME = '/dashboard'

const route = useRoute()
const router = useRouter()

// The catalog home has nothing behind it, so the control stays out of its header.
const visible = computed(() => route.name !== 'dashboard')

function goBack(): void {
  const back = (window.history.state as { back?: unknown } | null)?.back
  if (typeof back === 'string' && back) {
    router.back()
    return
  }
  // A page opened directly (new tab, bookmark) has no in-app history to return to.
  void router.push(HOME)
}
</script>
