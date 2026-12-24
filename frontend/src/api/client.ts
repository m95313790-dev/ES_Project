/** Same-origin API client. It never stores tokens or touches browser storage. */

export class ApiError extends Error {
  constructor(
    readonly code: string,
    message: string,
    readonly details: unknown[] = [],
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

type ErrorEnvelope = {
  error?: { code?: string; message?: string; details?: unknown[] }
}

export async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response
  try {
    response = await fetch(path, {
      ...init,
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', ...(init.headers ?? {}) },
    })
  } catch {
    throw new ApiError('network', 'Network unavailable')
  }

  let payload: unknown = null
  try {
    payload = await response.json()
  } catch {
    // Empty or non-JSON responses are handled by the caller mapping below.
  }

  if (!response.ok) {
    const envelope = payload && typeof payload === 'object' ? (payload as ErrorEnvelope) : {}
    const detail = envelope.error ?? {}
    throw new ApiError(
      detail.code ?? `http_${response.status}`,
      detail.message ?? 'Request failed',
      Array.isArray(detail.details) ? detail.details : [],
    )
  }
  return payload as T
}
