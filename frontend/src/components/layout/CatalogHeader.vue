<template>
  <header class="dash-header">
    <div class="dash-header-inner">
      <RouterLink to="/dashboard" class="dash-brand" aria-label="کتابخانه دیجیتال">
        <span class="brand-mark" aria-hidden="true">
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

      <BackLink />

      <nav class="dash-nav" aria-label="ناوبری کتابخانه">
        <RouterLink to="/dashboard" class="dash-nav-link" active-class="is-active">
          کتاب‌ها
        </RouterLink>
        <RouterLink
          v-if="isAuthenticated"
          to="/account"
          class="dash-nav-link"
          active-class="is-active"
        >
          داشبورد من
        </RouterLink>
        <RouterLink to="/shelf" class="dash-nav-link" active-class="is-active">
          قفسهٔ من
          <small v-if="shelfCount">{{ shelfCount.toLocaleString('fa-IR') }}</small>
        </RouterLink>
        <RouterLink v-if="isAdmin" to="/admin" class="dash-nav-link" active-class="is-active">
          پنل مدیر
        </RouterLink>
        <RouterLink to="/support" class="dash-nav-link" active-class="is-active">
          پشتیبانی
        </RouterLink>
      </nav>

      <button
        type="button"
        class="dash-theme"
        :aria-label="isDark ? 'تغییر به حالت روشن' : 'تغییر به حالت تاریک'"
        :title="isDark ? 'حالت روشن' : 'حالت تاریک'"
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
      </button>

      <div class="dash-user">
        <template v-if="isAuthenticated">
          <span class="dash-avatar" aria-hidden="true">{{ initial }}</span>
          <span class="dash-email" dir="ltr">{{ user?.email }}</span>
          <button type="button" class="dash-logout" :disabled="signingOut" @click="signOut">
            {{ signingOut ? 'در حال خروج…' : 'خروج' }}
          </button>
        </template>
        <div v-else class="dash-auth-pill">
          <RouterLink to="/login">ورود</RouterLink>
          <span aria-hidden="true">/</span>
          <RouterLink to="/signup">ثبت‌نام</RouterLink>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'
import { useShelf } from '../../stores/shelf'
import BackLink from './BackLink.vue'
import { useTheme } from '../../stores/theme'

const router = useRouter()
const auth = useAuth()
const { user, isAuthenticated, isAdmin } = auth
const { isDark, toggle: toggleTheme } = useTheme()
const { count: shelfCount } = useShelf()

const signingOut = ref(false)
const initial = computed(() => (user.value?.email ?? '؟').trim().charAt(0).toUpperCase())

async function signOut(): Promise<void> {
  if (signingOut.value) return
  signingOut.value = true
  await auth.logout()
  await router.push('/login')
}
</script>
