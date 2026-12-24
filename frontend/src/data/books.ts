/**
 * Demo catalog data.
 *
 * Fifty titles — authors, publishers, categories, ISBNs, page counts, prices, ratings, covers, and
 * the short publisher summaries — were read from public ketabrah.com book pages on 2026-11-27 so the
 * demo looks like the approved reference. Cover files live in `public/covers/`.
 * This is presentation data only: there is no catalog API, stock, or borrowing yet (F-005/F-007).
 */

import raw from './books.json'

export type BookGroup =
  | 'داستان و رمان'
  | 'روان‌شناسی'
  | 'مدیریت و موفقیت'
  | 'فلسفه'
  | 'کودک'
  | 'سلامت و تغذیه'
  | 'علم و فناوری'

export interface Book {
  id: string
  title: string
  author: string
  publisher: string
  category: string
  group: BookGroup
  isbn: string
  pages: string
  /** Price in IRR as published by the source; rendered in Toman. */
  price: number
  /** Demo discount percentage (F-025). Not sourced from ketabrah; shown as a sample promotion. */
  discountPercent?: number
  rating: number
  ratingCount: number
  description: string
  cover: string
}

export const BOOKS: Book[] = raw as Book[]
