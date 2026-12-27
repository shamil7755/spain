/**
 * Сколько раз урок пройден целиком (освоены все слова) — для подписи в списке уроков.
 *
 * Лежит отдельно от прогресса слов: «Пройти урок ещё раз» стирает прогресс слов урока, а счёт
 * прохождений должен остаться. С сервером уходит вместе с прогрессом (src/auth/sync.ts).
 */

import { mergePasses } from '../shared/progressMerge'

type LessonPasses = {
  /** Номер урока → сколько раз пройден. */
  counts: Record<string, number>
  /** Уже пройденным до появления счётчика уроками один раз засчитали по 1 (см. seedLessonPasses). */
  seeded?: boolean
}

const STORAGE_KEY = 'mnemonic-lesson-passes-v1'

let cache: LessonPasses | null = null
let saveListener: (() => void) | null = null

function normalize(value: unknown): LessonPasses {
  const out: LessonPasses = { counts: {} }
  if (!value || typeof value !== 'object') return out
  const v = value as { counts?: unknown; seeded?: unknown }
  if (v.counts && typeof v.counts === 'object') {
    for (const [lesson, n] of Object.entries(v.counts as Record<string, unknown>)) {
      if (typeof n === 'number' && n >= 1) out.counts[lesson] = Math.floor(n)
    }
  }
  if (v.seeded === true) out.seeded = true
  return out
}

function load(): LessonPasses {
  if (cache) return cache
  try {
    cache = normalize(JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null'))
  } catch {
    cache = { counts: {} }
  }
  return cache
}

function store(state: LessonPasses): void {
  cache = state
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  } catch {
    // Приватный режим или file:// — счёт проживёт до перезагрузки (и уйдёт на сервер).
  }
}

function save(state: LessonPasses): void {
  store(state)
  saveListener?.()
}

export function getLessonPasses(lessonNumber: number): number {
  return load().counts[String(lessonNumber)] ?? 0
}

/** Урок только что пройден целиком. */
export function recordLessonPass(lessonNumber: number): void {
  const state = load()
  const key = String(lessonNumber)
  state.counts[key] = (state.counts[key] ?? 0) + 1
  save(state)
}

/**
 * Один раз, при первом запуске со счётчиком: уроки, которые уже пройдены целиком, получают 1 —
 * иначе у них в списке не было бы ни одного прохождения. Сколько раз их проходили раньше,
 * неизвестно: до этой версии прохождения не считались.
 */
export function seedLessonPasses(lessonNumbers: number[], isPassed: (lessonNumber: number) => boolean): void {
  const state = load()
  if (state.seeded) return
  for (const n of lessonNumbers) {
    const key = String(n)
    if (!state.counts[key] && isPassed(n)) state.counts[key] = 1
  }
  state.seeded = true
  save(state)
}

/** Подписка на сохранение — для синхронизации с сервером. */
export function onLessonPassesSaved(listener: (() => void) | null): void {
  saveListener = listener
}

export function snapshotLessonPasses(): LessonPasses {
  return load()
}

/** Сводит счёт с сервера с локальным: по каждому уроку — больший. */
export function hydrateLessonPasses(value: unknown): void {
  if (!value || typeof value !== 'object') return
  store(normalize(mergePasses(load(), value)))
}
