import type { Session, Role } from './types'

const storageKey = 'muayin.session.v1'
let session: Session | null = null
export class ApiError extends Error {
  status: number
  constructor(status: number) { super(`HTTP ${status}`); this.status = status }
}
export function tokenRole(token: string): Role | undefined {
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
    return payload.role === 'customer' || payload.role === 'insurer' ? payload.role : undefined
  } catch { return undefined }
}
export function restoreSession(): Session | null {
  try {
    const saved = JSON.parse(sessionStorage.getItem(storageKey) || 'null')
    if (typeof saved?.token === 'string' && ['customer', 'insurer'].includes(saved.role)) {
      const payload = JSON.parse(atob(saved.token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
      if (typeof payload.exp === 'number' && payload.exp * 1000 > Date.now()) session = saved
      else sessionStorage.removeItem(storageKey)
    }
  } catch { /* An unavailable store does not prevent an in-memory session. */ }
  return session
}
export function saveSession(value: Session | null): boolean {
  session = value
  try {
    if (value) sessionStorage.setItem(storageKey, JSON.stringify(value))
    else sessionStorage.removeItem(storageKey)
    return true
  } catch { return false }
}
export async function request(path: string, options: RequestInit = {}): Promise<Response> {
  // Only same-origin API paths may receive a bearer token (including photo URLs).
  if (!path.startsWith('/api/v1/')) throw new Error('Invalid API path')
  const headers = new Headers(options.headers)
  const requestToken = session?.token
  if (requestToken) headers.set('Authorization', `Bearer ${requestToken}`)
  const response = await fetch(path, { ...options, headers, cache: 'no-store', redirect: 'error' })
  if (!response.ok) {
    if (response.status === 401 && requestToken && requestToken === session?.token) {
      saveSession(null)
      window.dispatchEvent(new Event('session-expired'))
    }
    throw new ApiError(response.status)
  }
  return response
}
export async function json<T>(path: string, options?: RequestInit): Promise<T> {
  return (await request(`/api/v1${path}`, options)).json() as Promise<T>
}
export function errorKey(error: unknown, login = false): string {
  if (!(error instanceof ApiError)) return 'networkError'
  return ({ 401: login ? 'credentials' : 'unauthorized', 403: 'forbidden', 404: 'notFound', 409: 'conflict',
    413: 'fileError', 415: 'fileError', 422: 'validation' } as Record<number, string>)[error.status] || 'serverError'
}

/** POST a new claim with real upload progress (fetch cannot report upload progress). */
export function uploadClaim<T>(body: FormData, idempotencyKey: string, onProgress: (fraction: number) => void): Promise<T> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    const requestToken = session?.token
    xhr.open('POST', '/api/v1/claims')
    if (requestToken) xhr.setRequestHeader('Authorization', `Bearer ${requestToken}`)
    xhr.setRequestHeader('Idempotency-Key', idempotencyKey)
    xhr.upload.onprogress = event => { if (event.lengthComputable) onProgress(event.loaded / event.total) }
    xhr.upload.onload = () => onProgress(1)
    xhr.onerror = () => reject(new Error('network'))
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try { resolve(JSON.parse(xhr.responseText) as T) } catch { reject(new ApiError(500)) }
        return
      }
      if (xhr.status === 401 && requestToken && requestToken === session?.token) {
        saveSession(null)
        window.dispatchEvent(new Event('session-expired'))
      }
      reject(new ApiError(xhr.status))
    }
    xhr.send(body)
  })
}
