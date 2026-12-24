<template>
  <RouterLink v-if="visible" to="/support" class="support-fab" aria-label="پشتیبانی: سوالی دارید؟">
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="1.9"
      stroke-linecap="round"
      stroke-linejoin="round"
      aria-hidden="true"
    >
      <path d="M4 14v-2a8 8 0 0 1 16 0v2" />
      <rect x="2" y="13" width="5" height="7" rx="2" />
      <rect x="17" y="13" width="5" height="7" rx="2" />
      <path d="M20 20v1a2 2 0 0 1-2 2h-3" />
    </svg>
    <span>سوالی دارید؟</span>
  </RouterLink>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

const route = useRoute()

// The reference shows this only on browsing pages, so the auth screens and the support page skip it.
const HIDDEN_ROUTES = new Set(['login', 'signup', 'support'])
const visible = computed(() => !HIDDEN_ROUTES.has(String(route.name ?? '')))
</script>
