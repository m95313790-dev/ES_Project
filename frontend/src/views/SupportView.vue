<template>
  <div class="dash-page">
    <CatalogHeader />

    <main class="dash-main support-main">
      <header class="support-hero">
        <p class="support-eyebrow">پشتیبانی</p>
        <h1>سوالی دارید؟</h1>
        <p>
          پاسخ پرسش‌های پرتکرار دربارهٔ حساب کاربری و کتابخانه در ادامه آمده است. اگر پاسخ خود را
          پیدا نکردید، از راه‌های ارتباطی همین صفحه استفاده کنید.
        </p>
      </header>

      <div class="support-grid">
        <section class="dash-card" aria-labelledby="faq-heading">
          <header class="support-section-head">
            <h2 id="faq-heading">پرسش‌های پرتکرار</h2>
            <span class="dash-chip">{{ faqs.length.toLocaleString('fa-IR') }} پرسش</span>
          </header>

          <details v-for="item in faqs" :key="item.question" class="faq-item">
            <summary>{{ item.question }}</summary>
            <p>{{ item.answer }}</p>
          </details>
        </section>

        <aside class="dash-card support-contact" aria-labelledby="contact-heading">
          <h2 id="contact-heading">ارتباط با ما</h2>
          <p>
            سامانهٔ تیکت و پشتیبانی آنلاین هنوز فعال نشده است. در نسخهٔ نمایشی می‌توانید پرسش‌های
            حساب کاربری را از راه دفتر کتابخانه پیگیری کنید.
          </p>
          <ul>
            <li>
              <span>ساعت پاسخ‌گویی</span>
              <strong>شنبه تا چهارشنبه، ۹ تا ۱۶</strong>
            </li>
            <li>
              <span>موضوع پرسش</span>
              <strong>حساب کاربری، ورود و کتاب‌ها</strong>
            </li>
            <li>
              <span>وضعیت پشتیبانی آنلاین</span>
              <strong>به زودی</strong>
            </li>
          </ul>
          <RouterLink to="/dashboard" class="dash-cta">بازگشت به کتاب‌ها</RouterLink>
        </aside>
      </div>
    </main>

    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
import CatalogHeader from '../components/layout/CatalogHeader.vue'
import SiteFooter from '../components/layout/SiteFooter.vue'

const faqs = [
  {
    question: 'چطور حساب کاربری بسازم؟',
    answer:
      'از صفحهٔ ثبت‌نام، ایمیل و یک رمز عبور حداقل ۱۲ کاراکتری شامل حرف و عدد وارد کنید. پس از ثبت‌نام به‌طور خودکار وارد کتابخانه می‌شوید.',
  },
  {
    question: 'چرا با تازه‌سازی صفحه از حساب خارج می‌شوم؟',
    answer:
      'در این نسخه نشست شما فقط در حافظهٔ همان تب نگه داشته می‌شود و در مرورگر ذخیره نمی‌شود؛ با تازه‌سازی یا بستن تب باید دوباره وارد شوید.',
  },
  {
    question: 'چطور کتاب امانت بگیرم؟',
    answer:
      'امانت و رزرو کتاب هنوز فعال نشده است. فهرست کتاب‌ها و جزئیات آن‌ها نمایش داده می‌شود، اما دکمهٔ «امانت کتاب» تا راه‌اندازی رسمی کتابخانه غیرفعال است.',
  },
  {
    question: 'ایمیل تأیید حساب را دریافت نکردم.',
    answer:
      'تأیید ایمیل در این نسخه اختیاری است و ورود یا استفاده از کتابخانه را محدود نمی‌کند. اگر نیاز به تأیید دارید، بعداً از همین صفحه پیگیری کنید.',
  },
  {
    question: 'اطلاعات و جلد کتاب‌ها از کجاست؟',
    answer:
      'اطلاعات و جلد کتاب‌ها برای نمایش نمونه از کتابراه (ketabrah.com) برداشته شده است و موجودی یا قیمت رسمی کتابخانه نیست.',
  },
]
</script>
