<template>
  <div class="admin-console">
    <aside class="admin-rail" aria-label="ناوبری پنل مدیریت">
      <div class="rail-brand">
        <span class="rail-logo" aria-hidden="true">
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
        <div>
          <strong>کتابخانه دیجیتال</strong>
          <small>دفتر کار مدیریت</small>
        </div>
      </div>

      <p class="rail-label">مدیریت کتابخانه</p>
      <nav class="rail-nav" aria-label="بخش‌های پنل مدیریت">
        <RouterLink to="/admin" class="rail-link" exact-active-class="is-active">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <rect x="3" y="3" width="7" height="7" rx="1.5" />
            <rect x="14" y="3" width="7" height="7" rx="1.5" />
            <rect x="3" y="14" width="7" height="7" rx="1.5" />
            <rect x="14" y="14" width="7" height="7" rx="1.5" />
          </svg>
          <span>نمای کلی</span>
        </RouterLink>
        <RouterLink to="/admin/books" class="rail-link" active-class="is-active">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            aria-hidden="true"
          >
            <path d="M8 6h13M8 12h13M8 18h13" />
            <circle cx="3.5" cy="6" r="1" fill="currentColor" />
            <circle cx="3.5" cy="12" r="1" fill="currentColor" />
            <circle cx="3.5" cy="18" r="1" fill="currentColor" />
          </svg>
          <span>مدیریت کتاب‌ها</span>
          <small class="rail-count">{{ bookCount.toLocaleString('fa-IR') }}</small>
        </RouterLink>
        <RouterLink to="/dashboard" class="rail-link">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <path d="M3 11.5 12 4l9 7.5" />
            <path d="M5 10v10h14V10" />
          </svg>
          <span>مشاهدهٔ کتابخانه</span>
        </RouterLink>
      </nav>

      <p class="rail-label">نیازمند API</p>
      <ul class="rail-soon">
        <li v-for="item in pendingSections" :key="item">
          <span>{{ item }}</span>
          <small>به زودی</small>
        </li>
      </ul>

      <p class="rail-label">حساب</p>
      <nav class="rail-nav" aria-label="حساب کاربری">
        <RouterLink to="/account" class="rail-link">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <circle cx="12" cy="8" r="4" />
            <path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5" />
          </svg>
          <span>داشبورد من</span>
        </RouterLink>
        <RouterLink to="/support" class="rail-link">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <circle cx="12" cy="12" r="9" />
            <path d="M9.5 9a2.5 2.5 0 1 1 3.6 2.2c-.7.4-1.1 1-1.1 1.8" />
            <circle cx="12" cy="17" r="0.7" fill="currentColor" />
          </svg>
          <span>پشتیبانی</span>
        </RouterLink>
      </nav>

      <div class="rail-user">
        <span class="rail-avatar" aria-hidden="true">{{ initial }}</span>
        <div>
          <strong dir="ltr">{{ user?.email }}</strong>
          <small>{{ roleLabel }}</small>
        </div>
        <button
          type="button"
          class="rail-logout"
          :disabled="signingOut"
          aria-label="خروج از حساب"
          title="خروج"
          @click="signOut"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3" />
            <path d="M10 8l-4 4 4 4M6 12h9" />
          </svg>
        </button>
      </div>
    </aside>

    <div class="admin-workspace">
      <header class="admin-topbar">
        <p class="admin-crumb">
          کتابخانه
          <span aria-hidden="true">/</span>
          <strong>{{ pageTitle }}</strong>
        </p>

        <form class="admin-topbar-search" role="search" @submit.prevent="searchCatalog">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <circle cx="11" cy="11" r="7" />
            <path d="m20 20-3.2-3.2" />
          </svg>
          <input
            v-model="term"
            type="search"
            placeholder="جست‌وجوی عنوان، نویسنده یا شابک کتاب…"
            aria-label="جست‌وجوی سریع در مدیریت کتاب‌ها"
          />
        </form>

        <span class="admin-date">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            aria-hidden="true"
          >
            <rect x="3" y="5" width="18" height="16" rx="2" />
            <path d="M8 3v4M16 3v4M3 10h18" />
          </svg>
          {{ today }}
        </span>

        <BackLink />
      </header>

      <main class="admin-workspace-main">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { BOOKS } from '../../data/books'
import { useAuth } from '../../stores/auth'
import BackLink from './BackLink.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuth()
const { user } = auth

const pendingSections = ['مدیریت کاربران', 'امانت‌ها و جریمه‌ها', 'گزارش‌ها']
const ROLE_LABELS: Record<string, string> = {
  Admin: 'مدیر سامانه',
  Librarian: 'کتابدار',
  Member: 'عضو کتابخانه',
}

const signingOut = ref(false)
const term = ref('')
const bookCount = computed(() => BOOKS.length)
const initial = computed(() => (user.value?.email ?? '؟').trim().charAt(0).toUpperCase())
const roleLabel = computed(() => ROLE_LABELS[user.value?.role ?? ''] ?? user.value?.role ?? '—')
const pageTitle = computed(() => {
  if (route.name === 'admin-books') return 'مدیریت کتاب‌ها'
  if (route.name === 'admin-book-detail') return 'جزئیات کتاب'
  return 'نمای کلی'
})
const today = new Date().toLocaleDateString('fa-IR', {
  weekday: 'long',
  day: 'numeric',
  month: 'long',
})

function searchCatalog(): void {
  const q = term.value.trim()
  void router.push({ name: 'admin-books', query: q ? { q } : {} })
}

async function signOut(): Promise<void> {
  if (signingOut.value) return
  signingOut.value = true
  await auth.logout()
  await router.push('/login')
}
</script>
