/**
 * Отметки «переделать» на карточке: картинка/ассоциация не работает или звук плохой.
 *
 * Хранятся локально (localStorage) и отправляются на сервер целиком под аккаунтом —
 * так же, как прогресс: запись идемпотентна, повторная отправка ничего не ломает.
 * Сводку для админа выдаёт бот командой /feedback.
 */
import { getToken, isOfflineBuild } from '../auth/api'
import { lessonFolderKey, normalizeWord } from '../shared/wordKey'

export type FeedbackKind = 'image' | 'audio'

type Mark = { lesson: number; es: string; image?: string; audio?: string }
type Marks = Record<string, Mark>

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

async function pushNow(): Promise<void> {
  if (isOfflineBuild || !getToken()) return
  try {
    const res = await fetch('/api/feedback', {
      method: 'PUT',
      keepalive: true,
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${getToken()}` },
      body: JSON.stringify({ marks }),
    })
    if (!res.ok) throw new Error(String(res.status))
  } catch {
    // Не дошло — повторим при следующей отметке или при следующем запуске.
    localStorage.setItem(`${STORAGE_KEY}-dirty`, '1')
    return
  }
  localStorage.removeItem(`${STORAGE_KEY}-dirty`)
}

function schedulePush(): void {
  localStorage.setItem(`${STORAGE_KEY}-dirty`, '1')
  clearTimeout(pushTimer)
  pushTimer = setTimeout(() => void pushNow(), PUSH_DELAY_MS)
}

/** При запуске досылаем то, что не ушло в прошлый раз (нет сети, закрыли вкладку). */
export function resendPendingFeedback(): void {
  try {
    if (localStorage.getItem(`${STORAGE_KEY}-dirty`)) void pushNow()
  } catch {
    // нет localStorage — нечего досылать
  }
}

export function isMarked(lesson: number, es: string, kind: FeedbackKind): boolean {
  return Boolean(marks[keyOf(lesson, es)]?.[kind])
}

/** Переключает отметку и возвращает новое состояние. */
export function toggleMark(lesson: number, es: string, kind: FeedbackKind): boolean {
  const key = keyOf(lesson, es)
  const mark: Mark = { ...(marks[key] ?? { lesson, es }) }
  const on = !mark[kind]
  if (on) mark[kind] = new Date().toISOString()
  else delete mark[kind]

  const next = { ...marks }
  if (mark.image || mark.audio) next[key] = mark
  else delete next[key]
  marks = next

  save(marks)
  schedulePush()
  return on
}
