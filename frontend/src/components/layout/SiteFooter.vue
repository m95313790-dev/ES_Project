<template>
  <footer class="site-footer">
    <div class="site-footer-inner">
      <div class="footer-brand">
        <span class="brand-name">کتابخانهٔ دیجیتال</span>
        <p>
          نسخهٔ نمایشی کتابخانه با کاتالوگ نمونه. اطلاعات و جلد کتاب‌ها از کتابراه (ketabrah.com)
          برداشته شده است.
        </p>
      </div>

      <nav class="footer-links" aria-label="پیوندهای پاصفحه">
        <RouterLink to="/dashboard">کتاب‌ها</RouterLink>
        <RouterLink to="/shelf">قفسهٔ من</RouterLink>
        <RouterLink to="/account">داشبورد من</RouterLink>
        <RouterLink to="/support">پشتیبانی</RouterLink>
        <RouterLink to="/privacy">حریم خصوصی</RouterLink>
      </nav>

      <p class="footer-meta">امانت و صف رزرو رسمی هنوز فعال نیست.</p>
    </div>
  </footer>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>
