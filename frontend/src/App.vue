<template>
  <RouterView />
  <SupportWidget />
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router'
import SupportWidget from './components/layout/SupportWidget.vue'
</script>
