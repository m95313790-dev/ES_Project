const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const MIN_PASSWORD_LENGTH = 12
const MAX_PASSWORD_LENGTH = 128

export function validateEmail(value: string): string {
  const email = value.trim()
  if (!email) return 'ایمیل الزامی است.'
  if (!EMAIL_PATTERN.test(email)) return 'ایمیل معتبر نیست.'
  return ''
}

export function validateLoginPassword(value: string): string {
  return value ? '' : 'رمز عبور الزامی است.'
}

export function validateSignupPassword(value: string): string {
  if (!value) return 'رمز عبور الزامی است.'
  if (value.length < MIN_PASSWORD_LENGTH) return 'رمز عبور باید حداقل ۱۲ کاراکتر باشد.'
  if (value.length > MAX_PASSWORD_LENGTH) return 'رمز عبور حداکثر ۱۲۸ کاراکتر می‌تواند باشد.'
  if (!/\d/.test(value)) return 'رمز عبور باید شامل عدد باشد.'
  if (!/\p{L}/u.test(value)) return 'رمز عبور باید شامل حرف باشد.'
  return ''
}

export function validateConfirm(password: string, confirm: string): string {
  if (!confirm) return 'تکرار رمز عبور الزامی است.'
  if (password !== confirm) return 'رمز عبور و تکرار آن مطابقت ندارند.'
  return ''
}
