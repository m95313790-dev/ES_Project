import { ApiError } from '../api/client'

const GENERIC = 'مشکلی پیش آمد. لطفاً دوباره تلاش کنید.'

const MESSAGES: Record<string, string> = {
  invalid_credentials: 'ایمیل یا رمز عبور اشتباه است.',
  email_already_registered: 'حسابی با این ایمیل قبلاً ثبت شده است.',
  rate_limited: 'تعداد تلاش‌ها زیاد است. لطفاً کمی بعد تلاش کنید.',
  account_disabled: 'این حساب غیرفعال است.',
  csrf_failed: 'نشست شما منقضی شده است. لطفاً دوباره تلاش کنید.',
  network: 'خطا در ارتباط با سرور. لطفاً دوباره تلاش کنید.',
}

export function persianError(error: unknown): string {
  if (!(error instanceof ApiError)) return GENERIC

  if (error.code === 'validation_error') {
    const details = error.details as Array<{ msg?: unknown }> | undefined
    const first = details?.find((item) => typeof item?.msg === 'string' && item.msg)
    if (first && typeof first.msg === 'string') return first.msg
    return 'لطفاً اطلاعات خود را بررسی کنید.'
  }
  return MESSAGES[error.code] ?? GENERIC
}
