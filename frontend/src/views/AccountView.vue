<template>
  <div class="dash-page" :class="{ 'is-light': !isDark }">
    <CatalogHeader />

    <main class="dash-main">
      <header class="account-hero">
        <div>
          <p class="support-eyebrow">داشبورد من</p>
          <h1>{{ user?.email }}</h1>
          <p>وضعیت حساب، امانت‌ها، رزروها و قفسهٔ شخصی شما در یک نگاه.</p>
        </div>
        <div class="account-badges">
          <span class="dash-chip">{{ roleLabel }}</span>
          <RouterLink v-if="isAdmin" to="/admin" class="catalog-chip">ورود به پنل مدیریت</RouterLink>
          <span class="dash-chip" :class="{ 'is-ok': user?.email_verified }">
            {{ user?.email_verified ? 'ایمیل تأیید شده' : 'ایمیل تأیید نشده' }}
          </span>
          <span class="dash-chip">{{ statusLabel }}</span>
        </div>
      </header>

      <div class="account-grid">
        <section class="dash-card" aria-labelledby="loans-heading">
          <header class="support-section-head">
            <h2 id="loans-heading">امانت‌های من</h2>
            <span class="dash-chip">۰ کتاب</span>
          </header>
          <div class="dash-empty">
            <p>هنوز کتابی امانت نگرفته‌اید.</p>
            <small>امانت، تاریخ سررسید و تمدید آنلاین پس از راه‌اندازی رسمی کتابخانه فعال می‌شود.</small>
          </div>
        </section>

        <section class="dash-card" aria-labelledby="holds-heading">
          <header class="support-section-head">
            <h2 id="holds-heading">رزروهای من</h2>
            <span class="dash-chip">{{ holdBooks.length.toLocaleString('fa-IR') }} رزرو</span>
          </header>
          <ul v-if="holdBooks.length" class="holds-list">
            <li v-for="book in holdBooks" :key="book.id">
              <RouterLink :to="`/books/${book.id}`">{{ book.title }}</RouterLink>
              <span class="holds-author">{{ book.author }}</span>
              <button type="button" class="hold-remove" @click="holds.remove(book.id)">
                لغو رزرو
              </button>
            </li>
          </ul>
          <div v-else class="dash-empty">
            <p>هنوز رزروی ثبت نکرده‌اید.</p>
            <small>
              «رزرو کتاب» را از صفحهٔ هر کتاب بزنید؛ درخواست‌ها روی همین مرورگر می‌مانند تا صف رزرو
              رسمی راه‌اندازی شود.
            </small>
          </div>
        </section>
      </div>

      <section class="dash-card" aria-labelledby="shelf-heading">
        <header class="support-section-head">
          <h2 id="shelf-heading">قفسهٔ من</h2>
          <span class="dash-chip">{{ shelfBooks.length.toLocaleString('fa-IR') }} کتاب</span>
        </header>

        <ShelfGrid v-if="shelfBooks.length" :books="shelfBooks" @remove="shelf.remove($event)" />
        <div v-else class="dash-empty">
          <p>قفسهٔ شما خالی است.</p>
          <small>از صفحهٔ هر کتاب، دکمهٔ «افزودن به قفسهٔ من» را بزنید. این فهرست روی همین مرورگر می‌ماند.</small>
          <RouterLink to="/dashboard" class="catalog-chip">دیدن کتاب‌ها</RouterLink>
        </div>
      </section>

      <section v-if="suggestions.length" class="dash-card" aria-labelledby="suggestions-heading">
        <header class="support-section-head">
          <h2 id="suggestions-heading">پیشنهاد بر اساس قفسهٔ شما</h2>
          <span class="dash-chip">هم‌دسته با کتاب‌های ذخیره‌شده</span>
        </header>
        <div class="book-grid">
          <RouterLink
            v-for="book in suggestions"
            :key="book.id"
            :to="`/books/${book.id}`"
            class="book-card"
          >
            <div class="book-cover">
              <img :src="book.cover" :alt="`جلد ${book.title}`" loading="lazy" />
            </div>
            <h3 class="book-title">{{ book.title }}</h3>
            <p class="book-author">{{ book.author }}</p>
            <div class="book-meta">
              <span class="book-rating">★ {{ formatRating(book.rating) }}</span>
              <span class="book-price">{{ formatPrice(book.price) }}</span>
            </div>
          </RouterLink>
        </div>
      </section>

      <p class="dash-note">
        <RouterLink to="/privacy">حریم خصوصی: چه داده‌هایی ذخیره می‌شود؟</RouterLink>
      </p>
    </main>

    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import CatalogHeader from '../components/layout/CatalogHeader.vue'
import SiteFooter from '../components/layout/SiteFooter.vue'
import ShelfGrid from '../components/shelf/ShelfGrid.vue'
import { BOOKS } from '../data/books'
import { useAuth } from '../stores/auth'
import { useHolds } from '../stores/holds'
import { useShelf } from '../stores/shelf'
import { useTheme } from '../stores/theme'
import { formatPrice, formatRating } from '../utils/format'

const { user, isAdmin } = useAuth()
const { isDark } = useTheme()
const shelf = useShelf()
const holds = useHolds()

const ROLE_LABELS: Record<string, string> = {
  Admin: 'مدیر سامانه',
  Librarian: 'کتابدار',
  Member: 'عضو کتابخانه',
}
const STATUS_LABELS: Record<string, string> = {
  active: 'فعال',
  disabled: 'غیرفعال',
  pending: 'در انتظار تأیید',
}

const roleLabel = computed(() => ROLE_LABELS[user.value?.role ?? ''] ?? user.value?.role ?? 'نامشخص')
const statusLabel = computed(
  () => STATUS_LABELS[user.value?.status ?? ''] ?? user.value?.status ?? 'نامشخص',
)

const shelfBooks = computed(() =>
  shelf.ids.value
    .map((id) => BOOKS.find((book) => book.id === id))
    .filter((book): book is (typeof BOOKS)[number] => Boolean(book)),
)

const holdBooks = computed(() =>
  holds.ids.value
    .map((id) => BOOKS.find((book) => book.id === id))
    .filter((book): book is (typeof BOOKS)[number] => Boolean(book)),
)

const suggestions = computed(() => {
  if (!shelfBooks.value.length) return []
  const groups = new Set(shelfBooks.value.map((book) => book.group))
  return BOOKS.filter(
    (book) => !shelf.ids.value.includes(book.id) && groups.has(book.group),
  ).slice(0, 4)
})
</script>
