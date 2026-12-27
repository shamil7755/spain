import { mergePractice, nextTime, type PracticeRecord } from '../shared/progressMerge'
import { STATS_KEY } from '../section1/practice/stats'
import { FOCUS_KEY, STORAGE_KEY } from '../section1/practice/practiceView'

/*
 * Практика урока одной записью для сервера: попытки и оценка (stats), подход (session) и
 * тренировка слабых мест (focus). На телефоне они лежат в своих ключах — здесь их собирают
 * вместе и раскладывают обратно. Рядом — когда меняли и что из этого уже на сервере.
 */

const META_KEY = 'mnemonic-practice-sync-v1'
type Meta = Record<string, { u: number; sent: number }>

function json<T>(key: string, fallback: T): T {
  try {
    const v = JSON.parse(localStorage.getItem(key) ?? 'null') as T | null
    return v && typeof v === 'object' ? v : fallback
  } catch {
    return fallback
  }
}

function save(key: string, value: unknown): void {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch {
    // Приватный режим или место кончилось.
  }
}

function meta(): Meta {
  const m = json<Meta>(META_KEY, {})
  // Практика, решённая до появления синхронизации: времени нет — отправить один раз.
  for (let n = 1; n <= 16; n++) {
    if (!m[n] && (localStorage.getItem(STATS_KEY + n) || json<Record<string, unknown>>(STORAGE_KEY, {})[n])) m[n] = { u: 1, sent: 0 }
  }
  return m
}

export function markPracticeChanged(lesson: number): void {
  const m = meta()
  m[lesson] = { u: nextTime(m[lesson]?.u), sent: m[lesson]?.sent ?? 0 }
  save(META_KEY, m)
}

export function markPracticeSent(lesson: number, u: number): void {
  const m = meta()
  if (m[lesson]) m[lesson].sent = Math.max(m[lesson].sent, u)
  save(META_KEY, m)
}

export function dirtyLessons(): number[] {
  return Object.entries(meta())
    .filter(([, v]) => v.u > v.sent)
    .map(([n]) => Number(n))
}

/** «1:1766…,2:0» — что есть на телефоне. */
export function practiceHave(): string {
  return Object.entries(meta())
    .map(([n, v]) => `${n}:${v.u}`)
    .join(',')
}

export function practiceRecord(lesson: number): PracticeRecord | null {
  const u = meta()[lesson]?.u
  if (!u) return null
  return {
    u,
    stats: json<PracticeRecord['stats']>(STATS_KEY + lesson, null),
    session: json<Record<string, unknown>>(STORAGE_KEY, {})[lesson] ?? null,
    focus: json<Record<string, unknown>>(FOCUS_KEY, {})[lesson] ?? null,
  }
}

/** Сводит запись с сервера с тем, что на телефоне. */
export function hydratePractice(lesson: number, remote: PracticeRecord): void {
  const local = practiceRecord(lesson)
  const merged = mergePractice(local, remote)
  if (merged.stats) save(STATS_KEY + lesson, merged.stats)
  for (const [key, value] of [
    [STORAGE_KEY, merged.session],
    [FOCUS_KEY, merged.focus],
  ] as const) {
    const all = json<Record<string, unknown>>(key, {})
    if (value) all[lesson] = value
    else delete all[lesson]
    save(key, all)
  }
  const m = meta()
  // На телефоне было что-то своё — отправить сведённое; иначе всё уже на сервере.
  m[lesson] = { u: merged.u, sent: local && merged.u !== remote.u ? (m[lesson]?.sent ?? 0) : remote.u }
  save(META_KEY, m)
}
