<template>
  <AuthShell
    title="ورود به کتابخانه دیجیتال"
    subtitle="به کتابخانهٔ شخصی، نشان‌شده‌ها و قفسهٔ خود وارد شوید."
    :notice="notice"
    :error="shownError"
  >
    <form novalidate @submit.prevent="submit()">
      <FormField
        v-model="values.email"
        label="ایمیل"
        name="email"
        type="email"
        autocomplete="email"
        placeholder="example@mail.com"
        :error="showError('email') ? errors.email : ''"
        @blur="touched.email = true"
      />
      <FormField
        v-model="values.password"
        label="رمز عبور"
        name="password"
        type="password"
        autocomplete="current-password"
        placeholder="••••••••"
        :error="showError('password') ? errors.password : ''"
        @blur="touched.password = true"
      />
      <button class="primary" type="submit" :disabled="loading">
        {{ loading ? 'در حال ورود…' : 'ورود به حساب' }}
      </button>
    </form>

    <div v-if="demoAdmin" class="demo-access">
      <span class="demo-access-title">دسترسی سریع نمایشی — فقط محیط توسعه</span>
      <button type="button" class="demo-access-btn" :disabled="loading" @click="signInAsAdmin">
        ورود به پنل مدیریت
      </button>
      <p class="demo-access-note">
        با حساب مدیر نمونهٔ <bdi dir="ltr">{{ demoAdmin.email }}</bdi> وارد می‌شوید و مستقیم به پنل
        مدیریت می‌روید. این میان‌بر در نسخهٔ نهایی نمایش داده نمی‌شود.
      </p>
    </div>

    <template #footer>
      حساب کاربری ندارید؟
      <RouterLink to="/signup">ثبت‌نام کنید</RouterLink>
    </template>
  </AuthShell>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import AuthShell from '../components/auth/AuthShell.vue'
import FormField from '../components/ui/FormField.vue'
import { useAuth } from '../stores/auth'
import { validateEmail, validateLoginPassword } from '../utils/validation'

const router = useRouter()
const auth = useAuth()
const { loading, error, login } = auth

const values = reactive({ email: '', password: '' })

// Development-only shortcut: Vite injects these from the gitignored `.env.development`.
// In a production build the demo block is absent and no credential reaches the bundle.
const demoEmail = import.meta.env.DEV ? import.meta.env.VITE_DEMO_ADMIN_EMAIL : undefined
const demoPassword = import.meta.env.DEV ? import.meta.env.VITE_DEMO_ADMIN_PASSWORD : undefined
const demoAdmin =
  demoEmail && demoPassword
    ? { email: String(demoEmail), password: String(demoPassword) }
    : null
const touched = reactive({ email: false, password: false })
const validationMessage = ref('')
const notice = ref('')

const errors = computed(() => ({
  email: validateEmail(values.email),
  password: validateLoginPassword(values.password),
}))
const shownError = computed(() => error.value ?? validationMessage.value)

if (auth.isAuthenticated.value) void router.replace('/dashboard')

function showError(field: 'email' | 'password'): boolean {
  return touched[field] || validationMessage.value !== ''
}

async function signInAsAdmin(): Promise<void> {
  if (!demoAdmin) return
  values.email = demoAdmin.email
  values.password = demoAdmin.password
  await submit('/admin')
}

async function submit(target = '/dashboard'): Promise<void> {
  validationMessage.value = ''
  notice.value = ''
  error.value = null

  if (errors.value.email || errors.value.password) {
    validationMessage.value = 'لطفاً اطلاعات خود را بررسی کنید.'
    touched.email = true
    touched.password = true
    return
  }

  try {
    await login(values.email.trim(), values.password)
    notice.value = 'ورود با موفقیت انجام شد.'
    await router.push(target)
  } catch {
    // The translated message is already exposed through the auth store.
  }
}
</script>
