<template>
  <section class="admin-view" aria-labelledby="admin-books-heading">
    <header class="admin-greeting">
      <div class="admin-greeting-main">
        <span class="admin-status-chip">
          {{ results.length.toLocaleString('fa-IR') }} از
          {{ BOOKS.length.toLocaleString('fa-IR') }} عنوان
        </span>
        <h1 id="admin-books-heading">مدیریت کتاب‌ها</h1>
        <p>
          فهرست کامل کتاب‌های سامانه، جست‌وجو و دسته‌بندی. ثبت، ویرایش و حذف کتاب پس از پیاده‌سازی
          F-005 (CRUD کاتالوگ) فعال می‌شود؛ این جدول فعلاً فقط می‌خواند.
        </p>
      </div>
      <div class="admin-actions">
        <RouterLink to="/admin" class="admin-btn">نمای کلی</RouterLink>
        <RouterLink to="/dashboard" class="admin-btn is-primary">مشاهدهٔ کتابخانه</RouterLink>
      </div>
    </header>

    <form class="admin-toolbar" role="search" @submit.prevent="runSearch">
      <input
        v-model="draft"
        type="search"
        class="admin-search"
        placeholder="نام کتاب، نویسنده، ناشر یا شابک…"
        aria-label="جست‌وجوی کتاب در پنل مدیریت"
      />
      <button type="submit" class="search-submit">جست‌وجو</button>
      <label class="admin-filter">
        <span>دسته</span>
        <select v-model="group">
          <option v-for="option in GROUPS" :key="option" :value="option">{{ option }}</option>
        </select>
      </label>
      <button
        v-if="draft || query || group !== 'همه'"
        type="button"
        class="catalog-chip"
        @click="reset"
      >
        پاک کردن
      </button>
      <span class="catalog-count" role="status">{{ status }}</span>
    </form>

    <div class="admin-table-wrap">
      <table class="admin-table">
        <caption class="sr-only">
          فهرست کتاب‌ها با دسته، قیمت، تخفیف و امتیاز
        </caption>
        <thead>
          <tr>
            <th scope="col">#</th>
            <th scope="col">عنوان</th>
            <th scope="col">نویسنده</th>
            <th scope="col">دسته</th>
            <th scope="col">قیمت</th>
            <th scope="col">تخفیف</th>
            <th scope="col">امتیاز</th>
            <th scope="col">جزئیات</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(book, index) in results" :key="book.id">
            <td class="admin-num">{{ (index + 1).toLocaleString('fa-IR') }}</td>
            <td class="admin-title">
              <RouterLink :to="`/admin/books/${book.id}`">{{ book.title }}</RouterLink>
            </td>
            <td>{{ book.author }}</td>
            <td>{{ book.group }}</td>
            <td class="admin-num">{{ formatPrice(book.price) }}</td>
            <td>
              <span v-if="book.discountPercent" class="deal-badge">
                {{ formatPercent(book.discountPercent) }}
              </span>
              <span v-else class="admin-muted">—</span>
            </td>
            <td class="admin-num">★ {{ formatRating(book.rating) }}</td>
            <td>
              <RouterLink :to="`/admin/books/${book.id}`" class="admin-detail-link">
                مشاهده
              </RouterLink>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-if="!results.length" class="dash-empty">کتابی با این مشخصات پیدا نشد.</p>
    </div>

    <p class="dash-note">
      اطلاعات و جلد کتاب‌ها برای نمایش نمونه از کتابراه (ketabrah.com) برداشته شده است. درصد تخفیف‌ها
      بخشی از همین دادهٔ نمایشی است و از منبع گرفته نشده.
    </p>
  </section>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { BOOKS, type Book, type BookGroup } from '../../data/books'
import { formatPercent, formatPrice, formatRating } from '../../utils/format'

const GROUPS: Array<'همه' | BookGroup> = [
  'همه',
  'داستان و رمان',
  'روان‌شناسی',
  'مدیریت و موفقیت',
  'فلسفه',
  'کودک',
  'سلامت و تغذیه',
  'علم و فناوری',
]

const route = useRoute()
const initialQuery = typeof route.query.q === 'string' ? route.query.q : ''

const draft = ref(initialQuery)
const query = ref(initialQuery)
const group = ref<'همه' | BookGroup>('همه')

// The admin topbar searches through the URL, so keep the table in sync with it.
watch(
  () => route.query.q,
  (value) => {
    const next = typeof value === 'string' ? value : ''
    draft.value = next
    query.value = next
  },
)

function matches(book: Book, needle: string): boolean {
  if (!needle) return true
  return [book.title, book.author, book.category, book.publisher, book.isbn].some((field) =>
    field.toLowerCase().includes(needle),
  )
}

const results = computed(() => {
  const needle = query.value.trim().toLowerCase()
  return BOOKS.filter(
    (book) =>
      (group.value === 'همه' || book.group === group.value) && matches(book, needle),
  )
})

const status = computed(() =>
  query.value
    ? `${results.value.length.toLocaleString('fa-IR')} نتیجه برای «${query.value}»`
    : `${results.value.length.toLocaleString('fa-IR')} کتاب`,
)

function runSearch(): void {
  query.value = draft.value.trim()
}

function reset(): void {
  draft.value = ''
  query.value = ''
  group.value = 'همه'
}
</script>
