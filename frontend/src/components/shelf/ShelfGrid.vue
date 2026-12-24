<template>
  <div class="book-grid shelf-grid">
    <article v-for="book in books" :key="book.id" class="shelf-item">
      <RouterLink :to="`/books/${book.id}`" class="book-card">
        <div class="book-cover">
          <img :src="book.cover" :alt="`جلد ${book.title}`" loading="lazy" />
        </div>
        <h3 class="book-title">{{ book.title }}</h3>
        <p class="book-author">{{ book.author }}</p>
      </RouterLink>
      <button type="button" class="shelf-remove" @click="emit('remove', book.id)">
        حذف از قفسه
      </button>
    </article>
  </div>
</template>

<script setup lang="ts">
import { RouterLink } from 'vue-router'
import type { Book } from '../../data/books'

defineProps<{ books: Book[] }>()
const emit = defineEmits<{ remove: [id: string] }>()
</script>
