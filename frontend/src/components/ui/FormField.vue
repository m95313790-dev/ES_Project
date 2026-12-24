<template>
  <div class="field">
    <label :for="id">{{ label }}</label>
    <div class="password-wrap" :class="[isLtr && !isPassword && 'ltr', isPassword && 'password-field']">
      <input
        :id="id"
        :name="name"
        :type="inputType"
        :value="modelValue"
        :placeholder="placeholder"
        :autocomplete="autocomplete"
        :dir="isLtr ? 'ltr' : undefined"
        :aria-invalid="Boolean(error)"
        :aria-describedby="error ? `${id}-error` : undefined"
        @input="onInput"
        @blur="$emit('blur')"
      />
      <button
        v-if="isPassword"
        type="button"
        class="password-toggle"
        :aria-label="show ? 'مخفی کردن رمز' : 'نمایش رمز'"
        @click="show = !show"
      >
        <svg
          v-if="show"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94" />
          <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19" />
          <path d="M14.12 14.12a3 3 0 1 1-4.24-4.24" />
          <line x1="1" y1="1" x2="23" y2="23" />
        </svg>
        <svg
          v-else
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z" />
          <circle cx="12" cy="12" r="3" />
        </svg>
      </button>
    </div>
    <p v-if="error" :id="`${id}-error`" role="alert" class="field-error">{{ error }}</p>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

const props = withDefaults(
  defineProps<{
    label: string
    name: string
    modelValue: string
    type?: string
    error?: string
    placeholder?: string
    autocomplete?: string
  }>(),
  { type: 'text', error: '', placeholder: '', autocomplete: 'off' },
)

const emit = defineEmits<{
  'update:modelValue': [value: string]
  blur: []
}>()

const show = ref(false)
const isPassword = computed(() => props.type === 'password')
const isLtr = computed(() => isPassword.value || props.type === 'email')
const inputType = computed(() => (isPassword.value && show.value ? 'text' : props.type))
const id = computed(() => `field-${props.name}`)

function onInput(event: Event): void {
  emit('update:modelValue', (event.target as HTMLInputElement).value)
}
</script>
