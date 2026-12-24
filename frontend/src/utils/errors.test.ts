import { describe, expect, it } from 'vitest'
import { ApiError } from '../api/client'
import { persianError } from './errors'

describe('Persian API error mapping', () => {
  it('maps known F-002 codes', () => {
    expect(persianError(new ApiError('invalid_credentials', 'Invalid email or password.'))).toBe(
      'ایمیل یا رمز عبور اشتباه است.',
    )
    expect(
      persianError(new ApiError('email_already_registered', 'An account with that email exists.')),
    ).toBe('حسابی با این ایمیل قبلاً ثبت شده است.')
    expect(persianError(new ApiError('rate_limited', 'Too many requests.'))).toBe(
      'تعداد تلاش‌ها زیاد است. لطفاً کمی بعد تلاش کنید.',
    )
  })

  it('uses the first validation detail when available', () => {
    const error = new ApiError('validation_error', 'The request failed validation.', [
      { loc: ['body', 'email'], msg: 'ایمیل نامعتبر است.', type: 'value_error' },
    ])
    expect(persianError(error)).toBe('ایمیل نامعتبر است.')
  })

  it('falls back safely for unknown codes and non-API errors', () => {
    expect(persianError(new ApiError('surprise', 'Internal detail'))).toBe(
      'مشکلی پیش آمد. لطفاً دوباره تلاش کنید.',
    )
    expect(persianError('boom')).toBe('مشکلی پیش آمد. لطفاً دوباره تلاش کنید.')
  })
})
