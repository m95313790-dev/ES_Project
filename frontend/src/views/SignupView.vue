<template>
  <AuthShell
    title="ایجاد حساب کاربری"
    subtitle="به عنوان عضو کتابخانه ثبت‌نام کنید و به قفسهٔ خود دسترسی بگیرید."
    :notice="notice"
    :error="shownError"
  >
    <div class="notice" role="status">ثبت نام تنها برای اعضای کتابخانه است.</div>
    <form novalidate @submit.prevent="submit">
      <FormField
        v-model="values.email"
        label="ایمیل"
        name="signup-email"
        type="email"
        autocomplete="email"
        placeholder="name@example.com"
        :error="showError('email') ? errors.email : ''"
        @blur="touched.email = true"
      />
      <FormField
        v-model="values.password"
        label="رمز عبور"
        name="signup-password"
        type="password"
        autocomplete="new-password"
        placeholder="حداقل ۱۲ کاراکتر شامل حرف و عدد"
        :error="showError('password') ? errors.password : ''"
        @blur="touched.password = true"
      />
      <FormField
        v-model="values.confirm"
        label="تکرار رمز عبور"
        name="signup-confirm"
        type="password"
        autocomplete="new-password"
        placeholder="رمز عبور را دوباره وارد کنید"
        :error="showError('confirm') ? errors.confirm : ''"
        @blur="touched.confirm = true"
      />
      <button class="primary" type="submit" :disabled="loading">
        {{ loading ? 'در حال ثبت نام…' : 'تکمیل ثبت نام' }}
      </button>
    </form>

    <template #footer>
      حساب دارید؟
      <RouterLink to="/login">وارد شوید</RouterLink>
    </template>
  </AuthShell>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import AuthShell from '../components/auth/AuthShell.vue'
import FormField from '../components/ui/FormField.vue'
import { useAuth } from '../stores/auth'
import { validateConfirm, validateEmail, validateSignupPassword } from '../utils/validation'

const router = useRouter()
const auth = useAuth()
const { loading, error, register } = auth

const values = reactive({ email: '', password: '', confirm: '' })
const touched = reactive({ email: false, password: false, confirm: false })
const validationMessage = ref('')
const notice = ref('')

const errors = computed(() => ({
  email: validateEmail(values.email),
  password: validateSignupPassword(values.password),
  confirm: validateConfirm(values.password, values.confirm),
}))
const shownError = computed(() => error.value ?? validationMessage.value)

if (auth.isAuthenticated.value) void router.replace('/dashboard')

function showError(field: 'email' | 'password' | 'confirm'): boolean {
  return touched[field] || validationMessage.value !== ''
}

async function submit(): Promise<void> {
  validationMessage.value = ''
  notice.value = ''
  error.value = null

  if (errors.value.email || errors.value.password || errors.value.confirm) {
    validationMessage.value = 'لطفاً اطلاعات خود را بررسی کنید.'
    touched.email = true
    touched.password = true
    touched.confirm = true
    return
  }

  try {
    await register(values.email.trim(), values.password)
    notice.value = 'ثبت نام و ورود با موفقیت انجام شد.'
    await router.push('/dashboard')
  } catch {
    // The translated message is already exposed through the auth store.
  }
}
</script>
