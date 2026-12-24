<template>
  <div class="dash-page" :class="{ 'is-light': !isDark }">
    <CatalogHeader />

    <main class="dash-main">
      <section class="catalog-hero hero" aria-labelledby="hero-heading">
        <div class="hero-copy">
          <span class="hero-eyebrow">کتابخانه دیجیتال و فروشگاه کتاب متنی</span>
          <h1 id="hero-heading">جست‌وجو، پیش‌نمایش و مطالعه در یک فضای یکپارچه</h1>
          <p>
            میان کتاب‌های متنی ناشران معتبر بگردید، جزئیات کامل و مشخصات هر عنوان را ببینید و
            کتابخانهٔ شخصی خود را بسازید.
          </p>

          <form class="catalog-search" role="search" @submit.prevent="runSearch">
            <div class="catalog-search-field">
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                aria-hidden="true"
              >
                <circle cx="11" cy="11" r="7" />
                <path d="m20 20-3.2-3.2" />
              </svg>
              <input
                v-model="draft"
                type="search"
                list="book-suggestions"
                placeholder="نام کتاب، نویسنده، ناشر یا شابک…"
                aria-label="جست‌وجوی کتاب"
              />
              <button
                v-if="draft"
                type="button"
                class="search-clear"
                aria-label="پاک کردن عبارت جست‌وجو"
                @click="clearSearch"
              >
                ×
              </button>
              <datalist id="book-suggestions">
                <option v-for="book in suggestions" :key="book.id" :value="book.title">
                  {{ book.author }}
                </option>
              </datalist>
            </div>
            <button type="submit" class="search-submit">جست‌وجو</button>
          </form>

          <dl class="hero-stats">
            <div>
              <dd>{{ BOOKS.length.toLocaleString('fa-IR') }}</dd>
              <dt>عنوان فعال</dt>
            </div>
            <div>
              <dd>{{ groupCount.toLocaleString('fa-IR') }}</dd>
              <dt>دسته</dt>
            </div>
            <div>
              <dd>{{ topRatedCount.toLocaleString('fa-IR') }}</dd>
              <dt>با امتیاز ۴٫۵ به بالا</dt>
            </div>
            <div>
              <dd>{{ discountedCount.toLocaleString('fa-IR') }}</dd>
              <dt>عنوان تخفیف‌دار</dt>
            </div>
          </dl>
        </div>

        <div class="hero-media">
          <img
            src="/images/catalog-hero.jpg"
            alt="میز مطالعه با چراغ رومیزی و کتاب باز در کتابخانه"
            width="1184"
            height="880"
          />
        </div>
      </section>

      <section v-if="showSpotlight" class="spotlight" aria-labelledby="spotlight-heading">
        <header class="catalog-section-head">
          <h2 id="spotlight-heading">پیشنهاد ویژه تحریریه</h2>
          <span class="section-hint">منتخب آثار پر مخاطب و جدید</span>
        </header>
        <div class="spotlight-row">
          <RouterLink
            v-for="book in spotlight"
            :key="book.id"
            :to="`/books/${book.id}`"
            class="spotlight-card"
          >
            <img :src="book.cover" :alt="`جلد ${book.title}`" loading="lazy" />
            <div class="spotlight-body">
              <span class="spotlight-group">{{ book.group }}</span>
              <h3>{{ book.title }}</h3>
              <p>{{ book.author }}</p>
              <span class="spotlight-rating">
                ★ {{ formatRating(book.rating) }} ·
                {{ book.ratingCount.toLocaleString('fa-IR') }} امتیاز
              </span>
            </div>
          </RouterLink>
        </div>
      </section>

      <section v-if="showDeals" class="spotlight deals" aria-labelledby="deals-heading">
        <header class="catalog-section-head">
          <h2 id="deals-heading">تخفیف‌های ویژه</h2>
          <span class="section-hint">بیشترین درصد تخفیف این فهرست</span>
        </header>
        <div class="spotlight-row">
          <RouterLink
            v-for="book in deals"
            :key="book.id"
            :to="`/books/${book.id}`"
            class="spotlight-card deal-card"
          >
            <span class="deal-badge deal-badge-float">
              {{ formatPercent(book.discountPercent ?? 0) }}
            </span>
            <img :src="book.cover" :alt="`جلد ${book.title}`" loading="lazy" />
            <div class="spotlight-body">
              <span class="spotlight-group">{{ book.group }}</span>
              <h3>{{ book.title }}</h3>
              <p>{{ book.author }}</p>
              <span class="deal-price">
                <s>{{ formatPrice(originalPrice(book.price, book.discountPercent)) }}</s>
                <strong>{{ formatPrice(book.price) }}</strong>
              </span>
            </div>
          </RouterLink>
        </div>
      </section>

      <div class="catalog-filters" role="group" aria-label="دسته‌بندی کتاب‌ها">
        <button
          v-for="group in GROUPS"
          :key="group"
          type="button"
          class="catalog-chip"
          :class="{ 'is-active': group === activeGroup }"
          :aria-pressed="group === activeGroup"
          @click="activeGroup = group"
        >
          {{ group }}
        </button>
        <button
          type="button"
          class="catalog-chip"
          :class="{ 'is-active': topRatedOnly }"
          :aria-pressed="topRatedOnly"
          @click="topRatedOnly = !topRatedOnly"
        >
          امتیاز ۴٫۵ به بالا
        </button>
      </div>

      <div class="catalog-controls">
        <label class="catalog-sort">
          <span>ترتیب</span>
          <select v-model="sort">
            <option value="default">پیشنهاد کتابخانه</option>
            <option value="rating">بیشترین امتیاز</option>
            <option value="discount">بیشترین تخفیف</option>
            <option value="price-asc">ارزان‌ترین</option>
            <option value="price-desc">گران‌ترین</option>
          </select>
        </label>
        <span class="catalog-count" role="status">{{ searchStatus || countLabel }}</span>
      </div>

      <section aria-labelledby="books-heading">
        <header class="catalog-section-head">
          <h2 id="books-heading">{{ activeGroup === 'همه' ? 'کتاب‌های تازه' : activeGroup }}</h2>
        </header>

        <div v-if="results.length" class="book-grid">
          <RouterLink
            v-for="book in results"
            :key="book.id"
            :to="`/books/${book.id}`"
            class="book-card"
          >
            <div class="book-cover">
              <img :src="book.cover" :alt="`جلد ${book.title}`" loading="lazy" />
              <span v-if="book.discountPercent" class="deal-badge">
                {{ formatPercent(book.discountPercent) }}
              </span>
            </div>
            <h3 class="book-title">{{ book.title }}</h3>
            <p class="book-author">{{ book.author }}</p>
            <div class="book-meta">
              <span class="book-rating">★ {{ formatRating(book.rating) }}</span>
              <span class="book-price">
                <s v-if="book.discountPercent" class="book-price-old">
                  {{ formatPrice(originalPrice(book.price, book.discountPercent)) }}
                </s>
                {{ formatPrice(book.price) }}
              </span>
            </div>
          </RouterLink>
        </div>

        <div v-else class="dash-empty">
          <p>کتابی با این مشخصات پیدا نشد.</p>
          <small>عبارت دیگری را جست‌وجو کنید یا همهٔ دسته‌ها را ببینید.</small>
          <button type="button" class="catalog-chip" @click="resetFilters">پاک کردن فیلترها</button>
        </div>
      </section>

      <p class="dash-note">
        اطلاعات و جلد کتاب‌ها برای نمایش نمونه از کتابراه (ketabrah.com) برداشته شده است. درصد
        تخفیف‌ها بخشی از همین دادهٔ نمایشی است و از منبع گرفته نشده.
      </p>
    </main>

    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink } from 'vue-router'
import CatalogHeader from '../components/layout/CatalogHeader.vue'
import SiteFooter from '../components/layout/SiteFooter.vue'
import { BOOKS, type Book, type BookGroup } from '../data/books'
import { useTheme } from '../stores/theme'
import { formatPercent, formatPrice, formatRating, originalPrice } from '../utils/format'

const { isDark } = useTheme()

type SortOrder = 'default' | 'rating' | 'discount' | 'price-asc' | 'price-desc'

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

const draft = ref('')
const query = ref('')
const activeGroup = ref<'همه' | BookGroup>('همه')
const topRatedOnly = ref(false)
const sort = ref<SortOrder>('default')

function matches(book: Book, needle: string): boolean {
  if (!needle) return true
  return [book.title, book.author, book.category, book.publisher, book.isbn].some((field) =>
    field.toLowerCase().includes(needle),
  )
}

const suggestions = computed(() => {
  const needle = draft.value.trim().toLowerCase()
  if (!needle) return []
  return BOOKS.filter((book) => matches(book, needle)).slice(0, 6)
})

const results = computed(() => {
  const needle = query.value.trim().toLowerCase()
  const list = BOOKS.filter((book) => {
    const inGroup = activeGroup.value === 'همه' || book.group === activeGroup.value
    const rated = !topRatedOnly.value || book.rating >= 4.5
    return inGroup && rated && matches(book, needle)
  })

  if (sort.value === 'rating') return [...list].sort((a, b) => b.rating - a.rating)
  if (sort.value === 'discount')
    return [...list].sort((a, b) => (b.discountPercent ?? 0) - (a.discountPercent ?? 0))
  if (sort.value === 'price-asc') return [...list].sort((a, b) => a.price - b.price)
  if (sort.value === 'price-desc') return [...list].sort((a, b) => b.price - a.price)
  return list
})

const countLabel = computed(() => `${results.value.length.toLocaleString('fa-IR')} کتاب`)
const searchStatus = computed(() =>
  query.value
    ? `${results.value.length.toLocaleString('fa-IR')} نتیجه برای «${query.value}»`
    : '',
)

const groupCount = computed(() => new Set(BOOKS.map((book) => book.group)).size)
const topRatedCount = computed(() => BOOKS.filter((book) => book.rating >= 4.5).length)
const discountedCount = computed(() => BOOKS.filter((book) => Boolean(book.discountPercent)).length)
const spotlight = computed(() => [...BOOKS].sort((a, b) => b.rating - a.rating).slice(0, 4))
const deals = computed(() =>
  [...BOOKS]
    .filter((book) => Boolean(book.discountPercent))
    .sort((a, b) => (b.discountPercent ?? 0) - (a.discountPercent ?? 0))
    .slice(0, 6),
)
const isBrowsing = computed(
  () => !query.value && activeGroup.value === 'همه' && !topRatedOnly.value,
)
const showSpotlight = computed(() => isBrowsing.value)
const showDeals = computed(() => isBrowsing.value && deals.value.length > 0)

function runSearch(): void {
  query.value = draft.value.trim()
}

function clearSearch(): void {
  draft.value = ''
  query.value = ''
}

function resetFilters(): void {
  clearSearch()
  activeGroup.value = 'همه'
  topRatedOnly.value = false
  sort.value = 'default'
}
</script>
