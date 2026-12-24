<template>
  <main class="auth-page" :class="{ 'is-light': !isDark }">
    <section class="auth-card">
      <div class="auth-top">
        <BackLink />
        <button
          type="button"
          class="auth-theme"
          :aria-label="isDark ? 'تغییر به حالت روشن' : 'تغییر به حالت تاریک'"
          @click="toggleTheme"
        >
          <svg
            v-if="isDark"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <circle cx="12" cy="12" r="4" />
            <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
          </svg>
          <svg
            v-else
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9z" />
          </svg>
          <span>{{ isDark ? 'حالت روشن' : 'حالت تاریک' }}</span>
        </button>
      </div>

      <RouterLink to="/login" class="auth-brand" aria-label="کتابخانه دیجیتال">
        <span class="auth-brand-tile" aria-hidden="true">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" />
            <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" />
          </svg>
        </span>
        <span class="brand-name">کتابخانه دیجیتال</span>
      </RouterLink>

      <nav class="auth-tabs" aria-label="ورود یا ثبت‌نام">
        <RouterLink
          to="/login"
          class="auth-tab"
          :class="{ 'is-active': activeTab === 'login' }"
          :aria-current="activeTab === 'login' ? 'page' : undefined"
        >
          ورود
        </RouterLink>
        <RouterLink
          to="/signup"
          class="auth-tab"
          :class="{ 'is-active': activeTab === 'signup' }"
          :aria-current="activeTab === 'signup' ? 'page' : undefined"
        >
          ثبت‌نام
        </RouterLink>
      </nav>

      <header class="auth-heading">
        <h1>{{ title }}</h1>
        <p>{{ subtitle }}</p>
      </header>

      <div v-if="notice" class="notice" role="status">{{ notice }}</div>
      <div v-if="error" class="alert" role="alert">{{ error }}</div>

      <slot />

      <p class="auth-footer"><slot name="footer" /></p>
    </section>
  </main>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { useTheme } from '../../stores/theme'
import BackLink from '../layout/BackLink.vue'

defineProps<{
  title: string
  subtitle: string
  notice?: string
  error?: string
}>()

// Shares the persisted site theme: dark by default, light variant of the same palette when chosen.
const { isDark, toggle: toggleTheme } = useTheme()

// The login/sign-up switch reflects the page that is open rather than a second state store.
const route = useRoute()
const activeTab = computed<'login' | 'signup'>(() =>
  route.name === 'signup' ? 'signup' : 'login',
)
</script>
