<template>
  <section class="admin-view" aria-labelledby="admin-heading">
    <header class="admin-greeting">
      <div class="admin-greeting-main">
        <span class="admin-status-chip">{{ roleLabel }}</span>
        <h1 id="admin-heading">سلام، {{ displayName }}</h1>
        <p>
          امروز {{ BOOKS.length.toLocaleString('fa-IR') }} عنوان در
          {{ groupCount.toLocaleString('fa-IR') }} دسته ثبت شده و
          {{ discounted.length.toLocaleString('fa-IR') }} کتاب تخفیف دارد. همهٔ این اعداد از فهرست
          واقعی همین سامانه محاسبه می‌شوند.
        </p>
      </div>

      <div class="admin-actions">
        <RouterLink to="/admin/books" class="admin-btn is-primary">مدیریت کتاب‌ها</RouterLink>
        <RouterLink to="/dashboard" class="admin-btn">مشاهدهٔ کتابخانه</RouterLink>
      </div>
    </header>

    <div class="admin-cards">
      <article
        v-for="card in cards"
        :key="card.label"
        class="admin-metric"
        :class="{ 'is-dark': card.dark, 'is-warn': card.warn }"
      >
        <div class="admin-metric-top">
          <span class="admin-metric-label">{{ card.label }}</span>
          <span class="admin-metric-icon" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path :d="card.icon" />
            </svg>
          </span>
        </div>
        <p class="admin-metric-value">{{ card.value }} <small>{{ card.unit }}</small></p>
        <span class="admin-metric-chip">{{ card.chip }}</span>
      </article>
    </div>

    <div class="admin-split">
      <section class="admin-panel" aria-labelledby="groups-heading">
        <header class="admin-panel-head">
          <div>
            <h2 id="groups-heading">توزیع دسته‌ها</h2>
            <p>تعداد عنوان‌ها در هر دستهٔ فهرست</p>
          </div>
          <RouterLink to="/admin/books" class="admin-panel-link">مشاهدهٔ همه</RouterLink>
        </header>
        <div class="admin-panel-body">
          <ul class="admin-bars">
            <li v-for="row in groupRows" :key="row.group">
              <span class="admin-bar-label">{{ row.group }}</span>
              <span class="admin-bar-track" aria-hidden="true">
                <span class="admin-bar-fill" :style="{ width: `${row.share}%` }"></span>
              </span>
              <span class="admin-bar-value">{{ row.count.toLocaleString('fa-IR') }}</span>
            </li>
          </ul>
        </div>
      </section>

      <section class="admin-panel" aria-labelledby="deals-heading">
        <header class="admin-panel-head">
          <div>
            <h2 id="deals-heading">تخفیف‌های فعال</h2>
            <p>{{ discounted.length.toLocaleString('fa-IR') }} عنوان تخفیف‌دار</p>
          </div>
        </header>
        <div class="admin-panel-body">
          <ul class="admin-deals">
            <li v-for="book in deals" :key="book.id">
              <div class="admin-deal-meta">
                <RouterLink :to="`/admin/books/${book.id}`">{{ book.title }}</RouterLink>
                <span class="admin-deal-sub">{{ book.author }} · {{ book.group }}</span>
              </div>
              <span class="deal-badge">{{ formatPercent(book.discountPercent ?? 0) }}</span>
              <span class="admin-deal-price">{{ formatPrice(book.price) }}</span>
            </li>
          </ul>
        </div>
      </section>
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
        این صفحه فقط چیدمان پنل مدیریت است و آمار آن از فهرست واقعی کتاب‌ها می‌آید. مدیریت کاربران
        (F-003)، امانت‌ها و جریمه‌ها (F-007/F-008) و گزارش‌ها (F-013) به API بک‌اند نیاز دارند و تا آن
        زمان هیچ عدد یا صفی برایشان نمایش داده نمی‌شود.
      </span>
    </p>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { BOOKS } from '../../data/books'
import { useAuth } from '../../stores/auth'
import { formatPercent, formatPrice } from '../../utils/format'

const { user } = useAuth()

const ROLE_LABELS: Record<string, string> = {
  Admin: 'مدیر سامانه',
  Librarian: 'کتابدار',
  Member: 'عضو کتابخانه',
}

const roleLabel = computed(() => ROLE_LABELS[user.value?.role ?? ''] ?? 'مدیر سامانه')
const displayName = computed(() => {
  const email = user.value?.email ?? ''
  const local = email.split('@')[0] ?? ''
  const cleaned = local.replace(/[._-]+/g, ' ').trim()
  return cleaned || 'مدیر'
})

const groupCount = computed(() => new Set(BOOKS.map((book) => book.group)).size)
const discounted = computed(() => BOOKS.filter((book) => Boolean(book.discountPercent)))
const averagePrice = computed(() =>
  Math.round(BOOKS.reduce((sum, book) => sum + book.price, 0) / BOOKS.length),
)

const cards = computed(() => [
  {
    label: 'عنوان‌های فهرست',
    value: BOOKS.length.toLocaleString('fa-IR'),
    unit: 'کتاب',
    chip: 'دادهٔ واقعی فهرست',
    icon: 'M4 5h7v14H4zM13 5h7v14h-7z',
    dark: false,
    warn: false,
  },
  {
    label: 'دسته‌بندی‌ها',
    value: groupCount.value.toLocaleString('fa-IR'),
    unit: 'دسته',
    chip: 'همهٔ گروه‌ها فعال',
    icon: 'M4 6h16M4 12h16M4 18h10',
    dark: false,
    warn: false,
  },
  {
    label: 'کتاب‌های تخفیف‌دار',
    value: discounted.value.length.toLocaleString('fa-IR'),
    unit: 'عنوان',
    chip: 'تخفیف نمایشی',
    icon: 'M4 12l7-7h9v9l-7 7zM15.5 8.5h.01',
    dark: false,
    warn: true,
  },
  {
    label: 'میانگین قیمت',
    value: formatPrice(averagePrice.value).replace(' تومان', ''),
    unit: 'تومان',
    chip: `بر پایهٔ ${BOOKS.length.toLocaleString('fa-IR')} عنوان`,
    icon: 'M12 3v18M8 7h8a3 3 0 0 1 0 6H8h9a3 3 0 0 1 0 6H8',
    dark: true,
    warn: false,
  },
])

const groupRows = computed(() => {
  const counts = new Map<string, number>()
  for (const book of BOOKS) counts.set(book.group, (counts.get(book.group) ?? 0) + 1)
  const max = Math.max(...counts.values())
  return [...counts.entries()]
    .sort((a, b) => b[1] - a[1])
    .map(([group, count]) => ({ group, count, share: Math.round((count / max) * 100) }))
})

const deals = computed(() =>
  [...discounted.value]
    .sort((a, b) => (b.discountPercent ?? 0) - (a.discountPercent ?? 0))
    .slice(0, 6),
)

</script>
