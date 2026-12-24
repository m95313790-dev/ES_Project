import { describe, expect, it } from 'vitest'
import {
  validateConfirm,
  validateEmail,
  validateLoginPassword,
  validateSignupPassword,
} from './validation'

describe('Persian form validation', () => {
  it('requires a well-formed email', () => {
    expect(validateEmail('')).toBe('ایمیل الزامی است.')
    expect(validateEmail('not-an-email')).toBe('ایمیل معتبر نیست.')
    expect(validateEmail('member@library.ir')).toBe('')
  })

  it('only requires a password for login', () => {
    expect(validateLoginPassword('')).toBe('رمز عبور الزامی است.')
    expect(validateLoginPassword('short')).toBe('')
  })

  it('enforces the backend password policy on sign-up', () => {
    expect(validateSignupPassword('')).toBe('رمز عبور الزامی است.')
    expect(validateSignupPassword('Short1')).toBe('رمز عبور باید حداقل ۱۲ کاراکتر باشد.')
    expect(validateSignupPassword('lettersonlyx')).toBe('رمز عبور باید شامل عدد باشد.')
    expect(validateSignupPassword('123456789012')).toBe('رمز عبور باید شامل حرف باشد.')
    expect(validateSignupPassword('DemoPass123!')).toBe('')
  })

  it('requires a matching confirmation', () => {
    expect(validateConfirm('DemoPass123!', '')).toBe('تکرار رمز عبور الزامی است.')
    expect(validateConfirm('DemoPass123!', 'OtherPass123!')).toBe(
      'رمز عبور و تکرار آن مطابقت ندارند.',
    )
    expect(validateConfirm('DemoPass123!', 'DemoPass123!')).toBe('')
  })
})
