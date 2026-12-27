/**
 * Клиент для серверной авторизации и синхронизации прогресса.
 *
 * Офлайн-сборка (`dist/index.html`, открытая через file://) сервера не знает —
 * там авторизация пропускается, а прогресс остаётся в localStorage, как раньше.
 */

import type { PracticeRecord } from '../shared/progressMerge'

const TOKEN_KEY = 'mnemonic-auth-token'
/** Кто вошёл — чтобы открыть приложение без интернета. */
const USER_KEY = 'mnemonic-auth-user'

export type AuthUser = {
  userId: string
  name?: string | null
  username?: string | null
  tgChatId?: string
}

export function getCachedUser(): AuthUser | null {
  try {
    const user = JSON.parse(localStorage.getItem(USER_KEY) ?? 'null') as AuthUser | null
    return user && typeof user.userId === 'string' ? user : null
  } catch {
    return null
  }
}

export function setCachedUser(user: AuthUser): void {
  try {
    localStorage.setItem(USER_KEY, JSON.stringify(user))
  } catch {
    // см. setToken
  }
}

export type ProgressPayload = {
  progress: Record<string, unknown>
  prefs: Record<string, unknown>
  /** Сколько раз пройден каждый урок (src/section1/lessonPasses.ts); у старых записей нет. */
  passes?: Record<string, unknown>
  /** Номер записи на сервере: растёт с каждым изменением. */
  rev?: number
}

/** На file:// нет ни сервера, ни смысла в авторизации — приложение работает локально. */
export const isOfflineBuild = typeof location !== 'undefined' && location.protocol === 'file:'

export function getToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_KEY)
  } catch {
    return null
  }
}

export function setToken(token: string): void {
  try {
    localStorage.setItem(TOKEN_KEY, token)
  } catch {
    // Приватный режим — сессия проживёт до перезагрузки вкладки.
  }
}

export function clearToken(): void {
  try {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  } catch {
    // см. setToken
  }
}

export type ApiResult<T> = { ok: true; data: T } | { ok: false; status: number; error: string }

/** Ждать вечно нельзя: на плохой связи fetch зависает, и пользователь смотрит на заглушку. */
const REQUEST_TIMEOUT_MS = 15000
const RETRY_DELAYS_MS = [400, 1200]

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

type RequestOptions = RequestInit & {
  /** Сколько ждать ответа. */
  timeoutMs?: number
  /** Повторять ли сетевой сбой (по умолчанию — да). */
  retry?: boolean
}

/** Нет связи или сервер временно не отвечает (перезапуск, 502) — это не отказ в доступе. */
export function isUnavailable(res: ApiResult<unknown>): boolean {
  return !res.ok && (res.status === 0 || res.status >= 500 || res.status === 429)
}

async function attempt<T>(path: string, { timeoutMs = REQUEST_TIMEOUT_MS, retry: _retry, ...init }: RequestOptions = {}): Promise<ApiResult<T>> {
  const token = getToken()
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), timeoutMs)

  try {
    const res = await fetch(path, {
      ...init,
      signal: controller.signal,
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...init.headers,
      },
    })

    const payload = await res.json().catch(() => ({}))
    if (!res.ok || payload?.ok === false) {
      return { ok: false, status: res.status, error: payload?.error ?? `http_${res.status}` }
    }
    return { ok: true, data: payload as T }
  } catch {
    return { ok: false, status: 0, error: 'network' }
  } finally {
    clearTimeout(timer)
  }
}

/**
 * Через VPN и на мобильной связи соединение рвётся то и дело, а одна неудачная попытка
 * сразу выкидывала пользователя на экран ошибки. Повторяем только сетевые сбои: ответ
 * сервера с отказом (неверный пароль, нет доступа) повторять бессмысленно.
 *
 * Ввод пароля не повторяем: код одноразовый, и если запрос всё же дошёл, второй попытке
 * достанется уже погашенный код.
 */
async function request<T>(path: string, init?: RequestOptions): Promise<ApiResult<T>> {
  const retryable = path !== '/api/auth/password' && init?.retry !== false

  let result = await attempt<T>(path, init)
  if (!retryable) return result

  for (const delay of RETRY_DELAYS_MS) {
    if (result.ok || result.error !== 'network') return result
    await sleep(delay)
    result = await attempt<T>(path, init)
  }

  return result
}

export function authViaTelegram(initData: string) {
  return request<{ user: AuthUser; token: string }>('/api/auth/telegram', {
    method: 'POST',
    body: JSON.stringify({ initData }),
  })
}

export function authViaPassword(password: string) {
  return request<{ user: AuthUser; token: string }>('/api/auth/password', {
    method: 'POST',
    body: JSON.stringify({ password }),
  })
}

export function fetchMe(options?: RequestOptions) {
  return request<{ userId: string; user: AuthUser | null }>('/api/me', options)
}

export function fetchProgress(options?: RequestOptions) {
  return request<{ data: ProgressPayload | null }>('/api/progress', options)
}

/**
 * Отправляет изменения. Сервер сводит их с тем, что у него есть; если за это время что-то
 * прислало другое устройство (номер записи другой) — возвращает весь сведённый прогресс в data.
 */
export function pushProgress(payload: ProgressPayload, options?: RequestOptions) {
  const body = JSON.stringify({ ...payload, merge: true })
  return request<{ rev: number; data?: ProgressPayload }>('/api/progress', {
    method: 'PUT',
    body,
    // Приложение сворачивают — запрос должен доехать. Предел браузера — 64 КБ.
    keepalive: body.length < 30_000,
    ...options,
  })
}

/** Практика уроков, которые на сервере новее: have — «урок:время» того, что есть здесь. */
export function fetchPractice(have: string, options?: RequestOptions) {
  return request<{ lessons: Record<string, PracticeRecord> }>(`/api/practice?have=${encodeURIComponent(have)}`, options)
}

export function pushPractice(lesson: number, data: PracticeRecord, options?: RequestOptions) {
  const body = JSON.stringify({ lesson, data })
  return request<{ u: number; data?: PracticeRecord }>('/api/practice', {
    method: 'PUT',
    body,
    keepalive: body.length < 30_000,
    ...options,
  })
}
