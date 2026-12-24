<template>
  <div class="dash-page" :class="{ 'is-light': !isDark }">
    <CatalogHeader />

    <main class="dash-main support-main">
      <header class="support-hero">
        <p class="support-eyebrow">حریم خصوصی</p>
        <h1>چه داده‌هایی ذخیره می‌شود؟</h1>
        <p>
          این صفحه به زبان ساده توضیح می‌دهد سامانهٔ نمایشی کتابخانه چه اطلاعاتی را نگه می‌دارد، کجا
          ذخیره می‌کند و چه چیزی ذخیره نمی‌کند.
        </p>
      </header>

      <div class="support-grid">
        <section class="dash-card" aria-labelledby="privacy-heading">
          <h2 id="privacy-heading">داده‌ها و محل نگهداری</h2>
          <dl class="privacy-facts">
            <div>
              <dt>حساب کاربری</dt>
              <dd>ایمیل، نقش، وضعیت و تاریخ تأیید ایمیل در دیتابیس سامانه نگه‌داری می‌شود.</dd>
            </div>
            <div>
              <dt>رمز عبور</dt>
              <dd>فقط به‌صورت هش Argon2id ذخیره می‌شود؛ متن رمز هیچ‌جا نگه‌داری نمی‌شود.</dd>
            </div>
            <div>
              <dt>نشست ورود</dt>
              <dd>توکن دسترسی فقط در حافظهٔ همان تب است و با تازه‌سازی صفحه پاک می‌شود.</dd>
            </div>
            <div>
              <dt>قفسهٔ من</dt>
              <dd>
                فقط شناسهٔ کتاب‌های ذخیره‌شده، روی همین مرورگر (localStorage) نگه‌داری می‌شود و به
                حساب شما ارسال نمی‌شود.
              </dd>
            </div>
            <div>
              <dt>درخواست رزرو</dt>
              <dd>
                فقط شناسهٔ کتاب‌هایی که «رزرو کتاب» را برایشان زده‌اید، روی همین مرورگر ذخیره می‌شود؛
                هیچ درخواستی به سرور فرستاده نمی‌شود تا سامانهٔ رسمی رزرو راه‌اندازی شود.
              </dd>
            </div>
            <div>
              <dt>انتخاب تم</dt>
              <dd>حالت تاریک یا روشن هم فقط روی همین مرورگر ذخیره می‌شود.</dd>
            </div>
            <div>
              <dt>تحلیل و ردیابی</dt>
              <dd>هیچ ابزار تحلیلی، تبلیغاتی یا ردیاب شخص ثالثی در این نسخه وجود ندارد.</dd>
            </div>
          </dl>
        </section>

        <aside class="dash-card support-contact" aria-labelledby="privacy-actions">
          <h2 id="privacy-actions">کنترل شما</h2>
          <p>
            برای پاک کردن قفسه یا رزروها کافی است در صفحهٔ «قفسهٔ من» آن‌ها را حذف کنید یا دادهٔ همین
            سایت را در مرورگر پاک کنید.
          </p>
          <ul>
            <li>
              <span>دادهٔ حساب</span>
              <strong>در دیتابیس سامانه</strong>
            </li>
            <li>
              <span>قفسه، رزرو و تم</span>
              <strong>فقط در همین مرورگر</strong>
            </li>
            <li>
              <span>ابزار تحلیلی</span>
              <strong>ندارد</strong>
            </li>
          </ul>
          <RouterLink to="/shelf" class="dash-cta">قفسهٔ من</RouterLink>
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
import { useTheme } from '../stores/theme'

const { isDark } = useTheme()
</script>
