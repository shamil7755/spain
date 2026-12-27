import {
  fetchPractice,
  fetchProgress,
  getToken,
  isOfflineBuild,
  pushPractice,
  pushProgress,
  type ProgressPayload,
} from './api'
import { hydrateProgress, onProgressSaved, snapshotProgress } from '../section3/progress'
import { getVisibilityPrefs, hydrateVisibilityPrefs, onPrefsSaved } from '../section1/visibilityPrefs'
import { hydrateLessonPasses, onLessonPassesSaved, snapshotLessonPasses } from '../section1/lessonPasses'
import { onPracticeSaved } from '../section1/practice/stats'
import {
  dirtyLessons,
  hydratePractice,
  markPracticeChanged,
  markPracticeSent,
  practiceHave,
  practiceRecord,
} from './practiceStore'

/*
 * Синхронизация с сервером. Главное правило — ничего не терять:
 *  - любое изменение сразу лежит на телефоне, а флаг «не отправлено» — рядом с ним, поэтому
 *    ответы без интернета доживут до следующего запуска;
 *  - наборы не затирают друг друга, а сводятся по времени изменения (src/shared/progressMerge.ts):
 *    и здесь, и на сервере;
 *  - не получилось отправить — повторяем: через паузу, когда появилась связь, когда вернулись
 *    в приложение.
 */

/** Пауза перед отправкой: во время урока ответы идут пачками, шлём один раз в конце. */
const PUSH_DELAY_MS = 1500
const RETRY_MS = [5_000, 20_000, 60_000, 300_000]
/** Вернулись в приложение спустя столько — забрать то, что сделано на другом устройстве. */
const REFRESH_AFTER_MS = 5 * 60_000

const DIRTY_KEY = 'mnemonic-sync-dirty-v1'
/** Время последней удачной отправки: дальше шлём только слова, изменённые после неё. */
const ACK_KEY = 'mnemonic-sync-ack-v1'
const REV_KEY = 'mnemonic-sync-rev-v1'
const USER_KEY = 'mnemonic-sync-user-v1'

function read(key: string): string | null {
  try {
    return localStorage.getItem(key)
  } catch {
    return null
  }
}

function write(key: string, value: string | null): void {
  try {
    if (value === null) localStorage.removeItem(key)
    else localStorage.setItem(key, value)
  } catch {
    // Приватный режим — проживёт до перезагрузки.
  }
}

let dirty = read(DIRTY_KEY) === '1'
let changes = 0
let timer: ReturnType<typeof setTimeout> | null = null
let running: Promise<void> | null = null
let failures = 0
let lastSyncAt = 0

function markDirty(): void {
  changes++
  if (!dirty) {
    dirty = true
    write(DIRTY_KEY, '1')
  }
  schedule(PUSH_DELAY_MS)
}

function schedule(delay: number): void {
  if (timer) clearTimeout(timer)
  timer = setTimeout(() => void sync(), delay)
}

function changedWords(): Record<string, unknown> {
  const all = snapshotProgress() as unknown as Record<string, { u?: number; fu?: number; lu?: number }>
  const ack = Number(read(ACK_KEY) ?? 0)
  if (!ack) return all
  const out: Record<string, unknown> = {}
  for (const [key, w] of Object.entries(all)) {
    if (Math.max(w.u ?? 0, w.fu ?? 0, w.lu ?? 0) >= ack) out[key] = w
  }
  return out
}

function applyRemote(data: ProgressPayload): void {
  hydrateProgress(data.progress)
  hydrateVisibilityPrefs(data.prefs)
  hydrateLessonPasses(data.passes)
  if (typeof data.rev === 'number') write(REV_KEY, String(data.rev))
}

/** Отправляет изменения слов. true — всё, что было на момент начала, на сервере. */
async function pushWords(leaving: boolean): Promise<boolean> {
  if (!dirty) return true
  const startedAt = Date.now()
  const version = changes
  const res = await pushProgress(
    {
      progress: changedWords(),
      prefs: getVisibilityPrefs() as unknown as Record<string, unknown>,
      passes: snapshotLessonPasses() as unknown as Record<string, unknown>,
      rev: Number(read(REV_KEY) ?? 0),
    },
    leaving ? { retry: false } : undefined
  )
  if (!res.ok) return false
  // Запас в минуту: часы могли перевести, а лишний раз отправленное слово ничего не портит.
  write(ACK_KEY, String(startedAt - 60_000))
  write(REV_KEY, String(res.data.rev))
  if (res.data.data) applyRemote(res.data.data)
  if (version === changes) {
    dirty = false
    write(DIRTY_KEY, null)
  }
  return true
}

async function pushPractices(leaving: boolean): Promise<boolean> {
  for (const lesson of dirtyLessons()) {
    const data = practiceRecord(lesson)
    if (!data) continue
    const res = await pushPractice(lesson, data, leaving ? { retry: false } : undefined)
    if (!res.ok) {
      // Сервер не принял именно эту запись — не держим из-за неё остальные.
      if (res.status === 400 || res.status === 413) continue
      return false
    }
    if (res.data.data) hydratePractice(lesson, res.data.data)
    markPracticeSent(lesson, data.u)
  }
  return true
}

function sync(leaving = false): Promise<void> {
  if (running) return running
  if (timer) clearTimeout(timer)
  timer = null
  if (!getToken()) return Promise.resolve()
  running = (async () => {
    const ok = (await pushWords(leaving)) && (await pushPractices(leaving))
    if (ok) {
      failures = 0
      lastSyncAt = Date.now()
    } else {
      failures++
    }
  })().finally(() => {
    running = null
    if (dirty || dirtyLessons().length) schedule(failures ? RETRY_MS[Math.min(failures, RETRY_MS.length) - 1]! : PUSH_DELAY_MS)
  })
  return running
}

const HYDRATE = { timeoutMs: 7000, retry: false }

async function pullWords(): Promise<void> {
  const res = await fetchProgress(HYDRATE)
  if (!res.ok) return
  if (res.data.data) applyRemote(res.data.data)
  // Первый запуск с новой синхронизацией: сверяем с сервером весь набор, что есть на телефоне.
  if (!read(ACK_KEY) && Object.keys(snapshotProgress()).length) {
    dirty = true
    write(DIRTY_KEY, '1')
  }
}

async function pullPractice(): Promise<void> {
  const res = await fetchPractice(practiceHave(), HYDRATE)
  if (!res.ok) return
  for (const [lesson, data] of Object.entries(res.data.lessons)) hydratePractice(Number(lesson), data)
}

/** Тянет прогресс с сервера до первой отрисовки, иначе счётчики уроков мигнут старыми. */
export async function hydrateFromServer(): Promise<void> {
  if (isOfflineBuild) return
  await Promise.all([pullWords(), pullPractice()])
  lastSyncAt = Date.now()
}

/**
 * На этом телефоне вошёл другой человек: чужой прогресс с его прогрессом не смешиваем.
 * Прежний откладываем в сторону под ключом его владельца и возвращаем, если он войдёт снова.
 * true — страница сейчас перезагрузится, дальше запускаться не нужно.
 */
export function adoptUser(userId: string | undefined): boolean {
  if (isOfflineBuild || !userId) return false
  const previous = read(USER_KEY)
  if (previous === userId) return false
  write(USER_KEY, userId)
  if (!previous || read(USER_KEY) !== userId) return false
  const own = (key: string): boolean =>
    /^mnemonic-(progress|lesson-passes|visibility|practice|sync-(dirty|ack|rev)|feedback|lesson-tab)/.test(key)
  try {
    const saved: Record<string, string> = {}
    for (const key of Object.keys(localStorage).filter(own)) {
      saved[key] = localStorage.getItem(key) ?? ''
      localStorage.removeItem(key)
    }
    localStorage.setItem(`mnemonic-saved:${previous}`, JSON.stringify(saved))
    const back = JSON.parse(localStorage.getItem(`mnemonic-saved:${userId}`) ?? '{}') as Record<string, string>
    for (const [key, value] of Object.entries(back)) localStorage.setItem(key, value)
    localStorage.removeItem(`mnemonic-saved:${userId}`)
  } catch {
    // Хранилище недоступно — смешивать нечего.
  }
  // Модули уже прочитали прежние данные в память.
  location.reload()
  return true
}

export function startProgressSync(): void {
  if (isOfflineBuild) return

  onProgressSaved(markDirty)
  onPrefsSaved(markDirty)
  onLessonPassesSaved(markDirty)
  onPracticeSaved((lesson) => {
    markPracticeChanged(lesson)
    schedule(PUSH_DELAY_MS)
  })
  if (dirty || dirtyLessons().length) schedule(PUSH_DELAY_MS)

  // Уход со страницы — досылаем то, что не успело уйти по таймеру.
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') {
      if (dirty || dirtyLessons().length) void sync(true)
    } else if (Date.now() - lastSyncAt > REFRESH_AFTER_MS) {
      void sync().then(() => hydrateFromServer())
    } else if (failures) {
      void sync()
    }
  })
  window.addEventListener('pagehide', () => {
    if (dirty || dirtyLessons().length) void sync(true)
  })
  window.addEventListener('online', () => {
    failures = 0
    void sync().then(() => hydrateFromServer())
  })
}
