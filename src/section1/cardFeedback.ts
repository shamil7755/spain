/**
 * Отметки «переделать» на карточке: картинка/ассоциация не работает или звук плохой.
 *
 * Хранятся локально (localStorage) и на сервере под аккаунтом. Перед каждой отправкой
 * локальный набор сводится с серверным (см. feedbackMerge.ts), поэтому отметки из разных
 * мест не затирают друг друга. Сводку для админа выдаёт бот командой /feedback.
 */
import { getToken, isOfflineBuild } from '../auth/api'
import { lessonFolderKey, normalizeWord } from '../shared/wordKey'
import { mergeMarks, offKey, sameMarks, type FeedbackKind, type Mark, type Marks } from './feedbackMerge'

export type { FeedbackKind }

const STORAGE_KEY = 'mnemonic-feedback-v1'
const PUSH_DELAY_MS = 800

function keyOf(lesson: number, es: string): string {
  return `${lessonFolderKey(lesson)}/${normalizeWord(es)}`
}

function load(): Marks {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? (JSON.parse(raw) as Marks) : {}
  } catch {
    return {}
  }
}

function save(marks: Marks): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(marks))
  } catch {
    // Приватный режим — отметка всё равно уйдёт на сервер.
  }
}

let marks = load()
let pushTimer: ReturnType<typeof setTimeout> | undefined

/** Плохая связь не должна держать приложение на заставке. */
function timeoutSignal(): AbortSignal {
  const c = new AbortController()
  setTimeout(() => c.abort(), 6000)
  return c.signal
}

function authHeaders(): Record<string, string> {
  return { Authorization: `Bearer ${getToken()}` }
}

/** Отметки с сервера. null — на сервере их ещё нет. Сбой сети или сервера — исключение. */
async function fetchRemote(): Promise<Marks | null> {
  const res = await fetch('/api/feedback', { headers: authHeaders(), signal: timeoutSignal() })
  if (!res.ok) throw new Error(String(res.status))
  const body = (await res.json()) as { data?: { marks?: unknown } | null }
  const remote = body.data?.marks
  return remote && typeof remote === 'object' ? (remote as Marks) : null
}

/**
 * Сводит локальные отметки с серверными и отправляет итог, если сервер от него отличается.
 * Сначала читаем сервер: набор уходит целиком, и без этого мы затёрли бы отметки, сделанные
 * в другом месте (Telegram, значок на экране «Домой», другой телефон).
 * Не получилось — локальные отметки остаются, сведём при следующей отметке или запуске.
 */
async function syncNow(): Promise<void> {
  if (isOfflineBuild || !getToken()) return
  try {
    const remote = await fetchRemote()
    const merged = mergeMarks(remote ?? {}, marks)
    if (!sameMarks(merged, marks)) {
      marks = merged
      save(marks)
    }
    if (remote && sameMarks(remote, merged)) return
    // Локально пусто и на сервере пусто — отправлять нечего.
    if (!remote && Object.keys(merged).length === 0) return

    const res = await fetch('/api/feedback', {
      method: 'PUT',
      keepalive: true,
      headers: { 'Content-Type': 'application/json', ...authHeaders() },
      body: JSON.stringify({ marks: merged }),
    })
    if (!res.ok) throw new Error(String(res.status))
  } catch {
    // Нет сети или сервер недоступен — повторим позже.
  }
}

function schedulePush(): void {
  clearTimeout(pushTimer)
  pushTimer = setTimeout(() => void syncNow(), PUSH_DELAY_MS)
}

/**
 * Запуск: забираем отметки с сервера до первой отрисовки (чтобы кнопки на карточках сразу
 * показывали верное состояние) и досылаем то, что не ушло в прошлый раз.
 */
export function hydrateFeedbackFromServer(): Promise<void> {
  return syncNow()
}

export function isMarked(lesson: number, es: string, kind: FeedbackKind): boolean {
  return Boolean(marks[keyOf(lesson, es)]?.[kind])
}

/** Переключает отметку и возвращает новое состояние. */
export function toggleMark(lesson: number, es: string, kind: FeedbackKind): boolean {
  const key = keyOf(lesson, es)
  const mark: Mark = { ...(marks[key] ?? { lesson, es }) }
  const on = !mark[kind]
  const now = new Date().toISOString()
  if (on) {
    mark[kind] = now
    delete mark[offKey(kind)]
  } else {
    // Снятие запоминаем со временем: иначе отметка вернулась бы с другого устройства.
    delete mark[kind]
    mark[offKey(kind)] = now
  }

  marks = { ...marks, [key]: mark }
  save(marks)
  schedulePush()
  return on
}
