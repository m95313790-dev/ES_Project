<template>
  <main class="auth-page">
    <BackLink />

    <section class="profile-card">
      <div class="profile-head">
        <span class="avatar" aria-hidden="true">{{ initial }}</span>
        <div>
          <h1>نمایه کاربری</h1>
          <p>اطلاعات حساب شما از سامانه احراز هویت بارگذاری شد.</p>
        </div>
      </div>

      <div class="detail">
        <span>ایمیل</span>
        <strong dir="ltr" class="ltr">{{ user?.email }}</strong>
      </div>
      <div class="detail">
        <span>نقش</span>
        <span class="badge">{{ roleLabel }}</span>
      </div>
      <div class="detail">
        <span>وضعیت حساب</span>
        <span class="badge muted">{{ user?.status ?? 'نامشخص' }}</span>
      </div>
      <div class="detail">
        <span>تأیید ایمیل</span>
        <span class="badge" :class="{ muted: !user?.email_verified }">
          {{ user?.email_verified ? 'تأیید شده' : 'تأیید نشده' }}
        </span>
      </div>

      <div class="actions">
        <RouterLink to="/dashboard">بازگشت به داشبورد</RouterLink>
        <RouterLink v-if="isAdmin" to="/admin" class="primary-link">پنل مدیریت</RouterLink>
      </div>

      <p class="auth-footer">با تازه کردن صفحه، نشست شما پایان می‌یابد.</p>
    </section>
  </main>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import BackLink from '../components/layout/BackLink.vue'
import { useAuth } from '../stores/auth'

const auth = useAuth()
const { user, isAdmin } = auth

const ROLE_LABELS: Record<string, string> = {
  Admin: 'مدیر سامانه',
  Librarian: 'کتابدار',
  Member: 'عضو کتابخانه',
}

const roleLabel = computed(() => ROLE_LABELS[user.value?.role ?? ''] ?? user.value?.role ?? 'نامشخص')
const initial = computed(() => (user.value?.email ?? '؟').trim().charAt(0).toUpperCase())
</script>
