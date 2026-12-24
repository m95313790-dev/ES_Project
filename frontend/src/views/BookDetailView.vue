<template>
  <div class="dash-page" :class="{ 'is-light': !isDark }">
    <CatalogHeader />

    <main class="dash-main">
      <template v-if="book">
        <nav class="book-breadcrumb" aria-label="مسیر صفحه">
          <RouterLink to="/dashboard">کتاب‌ها</RouterLink>
          <span aria-hidden="true">/</span>
          <span>{{ book.group }}</span>
        </nav>

        <article class="book-detail">
          <div
            class="book-detail-glow"
            aria-hidden="true"
            :style="{ backgroundImage: `url(${book.cover})` }"
          ></div>

          <div class="book-detail-cover">
            <img :src="book.cover" :alt="`جلد ${book.title}`" />
          </div>

          <div class="book-detail-body">
            <span class="dash-chip">{{ book.category }}</span>
            <h1>{{ book.title }}</h1>
            <p class="book-detail-author">نوشتهٔ {{ book.author }}</p>

            <div class="book-detail-rating">
              <span class="book-rating">★ {{ formatRating(book.rating) }}</span>
              <span>{{ book.ratingCount.toLocaleString('fa-IR') }} امتیاز از خوانندگان</span>
            </div>

            <p class="book-detail-desc">{{ book.description }}</p>

            <dl class="book-facts">
              <div>
                <dt>ناشر</dt>
                <dd>{{ book.publisher }}</dd>
              </div>
              <div>
                <dt>تعداد صفحات</dt>
                <dd>{{ Number(book.pages).toLocaleString('fa-IR') }}</dd>
              </div>
              <div>
                <dt>شابک</dt>
                <dd class="ltr" dir="ltr">{{ book.isbn }}</dd>
              </div>
              <div>
                <dt>قالب</dt>
                <dd>کتاب الکترونیکی</dd>
              </div>
            </dl>

            <div class="book-buy">
              <div>
                <span class="book-buy-label">
                  قیمت نسخهٔ الکترونیکی
                  <span v-if="book.discountPercent" class="deal-badge">
                    {{ formatPercent(book.discountPercent) }} تخفیف
                  </span>
                </span>
                <strong class="book-buy-price">{{ formatPrice(book.price) }}</strong>
                <s v-if="book.discountPercent" class="book-price-old">
                  {{ formatPrice(originalPrice(book.price, book.discountPercent)) }}
                </s>
              </div>
              <div class="book-actions">
                <button
                  type="button"
                  class="shelf-btn"
                  :class="{ 'is-on': inShelf }"
                  :aria-pressed="inShelf"
                  @click="shelf.toggle(book.id)"
                >
                  {{ inShelf ? 'در قفسهٔ من' : 'افزودن به قفسهٔ من' }}
                </button>
                <button
                  type="button"
                  class="dash-cta"
                  :class="{ 'is-on': reserved }"
                  :aria-pressed="reserved"
                  @click="toggleHold"
                >
                  {{ reserved ? 'رزرو ثبت شد' : 'رزرو کتاب' }}
                </button>
              </div>
            </div>
            <p v-if="holdStatus" class="book-buy-note" role="status">{{ holdStatus }}</p>
            <p class="book-buy-note">
              صف رزرو رسمی هنوز راه‌اندازی نشده است؛ «رزرو کتاب» درخواست شما را روی همین مرورگر
              ذخیره می‌کند تا سامانهٔ امانت و رزرو فعال شود.
            </p>
          </div>
        </article>

        <section v-if="related.length" class="related" aria-labelledby="related-heading">
          <header class="catalog-section-head">
            <h2 id="related-heading">کتاب‌های مشابه</h2>
            <RouterLink to="/dashboard" class="section-hint">همهٔ کتاب‌ها</RouterLink>
          </header>
          <div class="book-grid">
            <RouterLink
              v-for="entry in related"
              :key="entry.id"
              :to="`/books/${entry.id}`"
              class="book-card"
            >
              <div class="book-cover">
                <img :src="entry.cover" :alt="`جلد ${entry.title}`" loading="lazy" />
              </div>
              <h3 class="book-title">{{ entry.title }}</h3>
              <p class="book-author">{{ entry.author }}</p>
              <div class="book-meta">
                <span class="book-rating">★ {{ formatRating(entry.rating) }}</span>
                <span class="book-price">{{ formatPrice(entry.price) }}</span>
              </div>
            </RouterLink>
          </div>
        </section>

        <section class="citation" aria-labelledby="cite-heading">
          <div>
            <h2 id="cite-heading">استناد به این کتاب</h2>
            <p>برای استفاده در مقاله یا پروژه، یکی از قالب‌های استاندارد را کپی کنید.</p>
          </div>
          <div class="citation-actions">
            <button type="button" class="shelf-btn" @click="copyCitation('apa')">کپی APA</button>
            <button type="button" class="shelf-btn" @click="copyCitation('mla')">کپی MLA</button>
          </div>
          <p v-if="copyStatus" class="citation-status" role="status">{{ copyStatus }}</p>
        </section>

        <p class="dash-note">
          اطلاعات و جلد این کتاب برای نمایش نمونه از کتابراه (ketabrah.com) برداشته شده است.
        </p>
      </template>

      <section v-else class="panel book-missing">
        <div class="panel-icon" aria-hidden="true">ک</div>
        <h1>کتاب پیدا نشد</h1>
        <p>کتابی با این شناسه در فهرست نمونه وجود ندارد.</p>
        <div class="actions">
          <RouterLink to="/dashboard" class="primary-link">بازگشت به کتاب‌ها</RouterLink>
        </div>
      </section>
    </main>

    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import CatalogHeader from '../components/layout/CatalogHeader.vue'
import SiteFooter from '../components/layout/SiteFooter.vue'
import { BOOKS } from '../data/books'
import { useHolds } from '../stores/holds'
import { useShelf } from '../stores/shelf'
import { useTheme } from '../stores/theme'
import { formatPercent, formatPrice, formatRating, originalPrice } from '../utils/format'

const route = useRoute()
const { isDark } = useTheme()
const shelf = useShelf()
const holds = useHolds()

const book = computed(() => BOOKS.find((entry) => entry.id === String(route.params.id)) ?? null)
const inShelf = computed(() => (book.value ? shelf.has(book.value.id) : false))
const reserved = computed(() => (book.value ? holds.has(book.value.id) : false))
const related = computed(() => {
  if (!book.value) return []
  const current = book.value
  return BOOKS.filter((entry) => entry.group === current.group && entry.id !== current.id).slice(0, 4)
})

const holdStatus = ref('')
const copyStatus = ref('')

function toggleHold(): void {
  if (!book.value) return
  if (reserved.value) {
    holds.remove(book.value.id)
    holdStatus.value = 'رزرو این کتاب لغو شد.'
    return
  }
  holds.add(book.value.id)
  holdStatus.value =
    'درخواست رزرو شما روی همین مرورگر ذخیره شد؛ پس از راه‌اندازی سامانهٔ رزرو به کتابخانه ارسال می‌شود.'
}

async function copyCitation(style: 'apa' | 'mla'): Promise<void> {
  if (!book.value) return
  const { author, title, publisher } = book.value
  const citation =
    style === 'apa'
      ? `${author}. (n.d.). ${title}. ${publisher}.`
      : `${author}. ${title}. ${publisher}, n.d.`

  try {
    await navigator.clipboard.writeText(citation)
    copyStatus.value = `استناد ${style.toUpperCase()} کپی شد.`
  } catch {
    copyStatus.value = 'مرورگر اجازهٔ کپی نداد؛ می‌توانید متن استناد را از همین صفحه بردارید.'
  }
}
</script>
