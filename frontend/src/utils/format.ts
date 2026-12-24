/** Persian display helpers for catalog prices and ratings. */

export function formatPrice(rial: number): string {
  return `${(rial / 10).toLocaleString('fa-IR')} تومان`
}

export function originalPrice(price: number, discountPercent = 0): number {
  if (discountPercent <= 0 || discountPercent >= 100) return price
  // Rounded to 1,000 Toman so the struck-through price never shows a fraction.
  return Math.round(price / (1 - discountPercent / 100) / 10000) * 10000
}

export function formatPercent(value: number): string {
  return `${value.toLocaleString('fa-IR')}٪`
}

export function formatRating(value: number): string {
  return value.toLocaleString('fa-IR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
}
