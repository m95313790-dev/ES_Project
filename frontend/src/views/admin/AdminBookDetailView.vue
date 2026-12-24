<template>
  <section class="admin-view" aria-labelledby="admin-book-heading">
    <template v-if="book">
      <header class="admin-greeting">
        <div class="admin-greeting-main">
          <span class="admin-status-chip">جزئیات کتاب · پنل مدیریت</span>
          <h1 id="admin-book-heading">{{ book.title }}</h1>
          <p>
            {{ book.author }} · {{ book.group }} · کد کتاب
            <span dir="ltr">{{ book.id }}</span>
          </p>
        </div>
        <div class="admin-actions">
          <RouterLink to="/admin/books" class="admin-btn">بازگشت به فهرست</RouterLink>
          <RouterLink :to="`/books/${book.id}`" class="admin-btn is-primary">
            مشاهده در کتابخانه
          </RouterLink>
        </div>
      </header>

      <div class="admin-detail">
        <aside class="admin-detail-cover">
          <img :src="book.cover" :alt="`جلد ${book.title}`" />
          <span class="admin-detail-rating">★ {{ formatRating(book.rating) }}</span>
          <small>{{ book.ratingCount.toLocaleString('fa-IR') }} امتیاز خوانندگان</small>
        </aside>

        <div class="admin-detail-body">
          <section class="admin-panel" aria-labelledby="admin-book-facts">
            <header class="admin-panel-head">
              <div>
                <h2 id="admin-book-facts">مشخصات کتاب</h2>
                <p>اطلاعات ثبت‌شده در فهرست سامانه</p>
              </div>
            </header>
            <div class="admin-panel-body">
              <dl class="admin-facts">
                <div>
                  <dt>نویسنده</dt>
                  <dd>{{ book.author }}</dd>
                </div>
                <div>
                  <dt>ناشر</dt>
                  <dd>{{ book.publisher }}</dd>
                </div>
                <div>
                  <dt>دسته</dt>
                  <dd>{{ book.group }}</dd>
                </div>
                <div>
                  <dt>موضوع</dt>
                  <dd>{{ book.category }}</dd>
                </div>
                <div>
                  <dt>تعداد صفحات</dt>
                  <dd>{{ Number(book.pages).toLocaleString('fa-IR') }}</dd>
                </div>
                <div>
                  <dt>شابک</dt>
                  <dd dir="ltr">{{ book.isbn }}</dd>
                </div>
                <div>
                  <dt>شناسهٔ کتاب</dt>
                  <dd dir="ltr">{{ book.id }}</dd>
                </div>
                <div>
                  <dt>قالب</dt>
                  <dd>کتاب الکترونیکی</dd>
                </div>
              </dl>
            </div>
          </section>

          <section class="admin-panel" aria-labelledby="admin-book-price">
            <header class="admin-panel-head">
              <div>
                <h2 id="admin-book-price">قیمت و تخفیف</h2>
                <p>قیمت فهرست به تومان</p>
              </div>
              <span v-if="book.discountPercent" class="deal-badge">
                {{ formatPercent(book.discountPercent) }}
              </span>
            </header>
            <div class="admin-panel-body">
              <p class="admin-detail-price">
                {{ formatPrice(book.price) }}
                <s v-if="book.discountPercent">
                  {{ formatPrice(originalPrice(book.price, book.discountPercent)) }}
                </s>
              </p>
              <p class="admin-detail-hint">
                <template v-if="book.discountPercent">
                  درصد تخفیف بخشی از دادهٔ نمایشی این نسخه است و از منبع کتاب گرفته نشده.
                </template>
                <template v-else>این کتاب در حال حاضر تخفیف ندارد.</template>
              </p>
            </div>
          </section>

          <section class="admin-panel" aria-labelledby="admin-book-desc">
            <header class="admin-panel-head">
              <div>
                <h2 id="admin-book-desc">معرفی کتاب</h2>
                <p>خلاصهٔ ناشر</p>
              </div>
            </header>
            <div class="admin-panel-body">
              <p class="admin-detail-desc">{{ book.description }}</p>
            </div>
          </section>
        </div>
      </div>

      <p class="admin-note">
        <svg
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          aria-hidden="true"
        >
          <circle cx="12" cy="12" r="9" />
          <path d="M12 11v5" stroke-linecap="round" />
          <circle cx="12" cy="8" r="0.8" fill="currentColor" />
        </svg>
        <span>
          این صفحه فقط جزئیات کتاب را برای مدیر نمایش می‌دهد و داده‌ای تغییر نمی‌دهد. ویرایش و حذف
          کتاب پس از پیاده‌سازی F-005 (CRUD کاتالوگ) فعال می‌شود.
        </span>
      </p>
    </template>

    <section v-else class="admin-detail-missing" aria-labelledby="admin-book-missing">
      <h1 id="admin-book-missing">کتاب پیدا نشد</h1>
      <p>کتابی با این شناسه در فهرست سامانه وجود ندارد.</p>
      <RouterLink to="/admin/books" class="admin-btn is-primary">بازگشت به فهرست کتاب‌ها</RouterLink>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { BOOKS } from '../../data/books'
import { formatPercent, formatPrice, formatRating, originalPrice } from '../../utils/format'

const route = useRoute()

const book = computed(() => BOOKS.find((entry) => entry.id === String(route.params.id)) ?? null)
</script>
