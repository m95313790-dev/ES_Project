<template>
  <div class="dash-page" :class="{ 'is-light': !isDark }">
    <CatalogHeader />

    <main class="dash-main">
      <header class="account-hero">
        <div>
          <p class="support-eyebrow">قفسهٔ من</p>
          <h1>کتاب‌های ذخیره‌شده</h1>
          <p>کتاب‌ها و درخواست‌های رزرو شما روی همین مرورگر نگه‌داری می‌شوند.</p>
        </div>
        <div class="account-badges">
          <span class="dash-chip">{{ shelfBooks.length.toLocaleString('fa-IR') }} کتاب در قفسه</span>
          <span class="dash-chip">{{ holdBooks.length.toLocaleString('fa-IR') }} درخواست رزرو</span>
        </div>
      </header>

      <section class="dash-card" aria-labelledby="shelf-heading">
        <header class="support-section-head">
          <h2 id="shelf-heading">قفسهٔ من</h2>
          <RouterLink to="/dashboard" class="catalog-chip">افزودن کتاب تازه</RouterLink>
        </header>

        <ShelfGrid v-if="shelfBooks.length" :books="shelfBooks" @remove="shelf.remove($event)" />
        <div v-else class="dash-empty">
          <p>قفسهٔ شما خالی است.</p>
          <small>
            از صفحهٔ هر کتاب، دکمهٔ «افزودن به قفسهٔ من» را بزنید. این فهرست روی همین مرورگر می‌ماند.
          </small>
          <RouterLink to="/dashboard" class="catalog-chip">دیدن کتاب‌ها</RouterLink>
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
            در صفحهٔ هر کتاب، دکمهٔ «رزرو کتاب» درخواست را روی همین مرورگر ثبت می‌کند تا سامانهٔ
            رسمی امانت و صف رزرو راه‌اندازی شود.
          </small>
          <RouterLink to="/dashboard" class="catalog-chip">دیدن کتاب‌ها</RouterLink>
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
import { BOOKS, type Book } from '../data/books'
import { useHolds } from '../stores/holds'
import { useShelf } from '../stores/shelf'
import { useTheme } from '../stores/theme'

const { isDark } = useTheme()
const shelf = useShelf()
const holds = useHolds()

function resolve(ids: readonly string[]): Book[] {
  return ids
    .map((id) => BOOKS.find((book) => book.id === id))
    .filter((book): book is Book => Boolean(book))
}

const shelfBooks = computed(() => resolve(shelf.ids.value))
const holdBooks = computed(() => resolve(holds.ids.value))
</script>
