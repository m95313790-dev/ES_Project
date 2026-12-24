<template>
  <main class="auth-page">
    <BackLink />

    <section class="panel">
      <div class="panel-icon" aria-hidden="true">!</div>
      <h1>دسترسی مجاز نیست</h1>
      <p>
        حساب شما اجازه مشاهده این بخش را ندارد. این بررسی تنها برای تجربه کاربری است و تصمیم نهایی
        در سامانه گرفته می‌شود.
      </p>
      <div class="actions">
        <RouterLink to="/dashboard" class="primary-link">بازگشت به داشبورد</RouterLink>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
import BackLink from '../components/layout/BackLink.vue'
</script>
