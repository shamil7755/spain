/*
 * Слияние прогресса с двух устройств. Один и тот же код работает в приложении и на сервере
 * (server/index.js импортирует этот файл: Node сам убирает типы), поэтому здесь нет импортов
 * и обращений к браузеру.
 *
 * Правило: у каждой записи есть время последнего изменения, побеждает более поздняя. Записи без
 * времени (до версии 0.5.0) сравниваются по числу показов и ответов — теряется меньше.
 */

export type MergeWord = {
  seen?: boolean
  seenCount?: number
  knowCount?: number
  learnCount?: number
  isFavorite?: boolean
  toLearn?: boolean
  /** Время изменения учебных полей, «избранного» и списка «Учить» — у каждого своё (мс). */
  u?: number
  fu?: number
  lu?: number
  [key: string]: unknown
}

export type MergeProgress = Record<string, MergeWord>

/** Часы на телефоне могут спешить: запись «из будущего» иначе побеждала бы всегда. */
export function clampTime(t: unknown, now: number): number {
  return typeof t === 'number' && Number.isFinite(t) && t > 0 ? Math.min(t, now) : 0
}

/** Время нового изменения: не раньше прошлого, даже если часы перевели назад. */
export function nextTime(prev: unknown): number {
  const now = Date.now()
  return typeof prev === 'number' && prev >= now ? prev + 1 : now
}

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v)
}

const time = (v: unknown): number => (typeof v === 'number' ? v : 0)
const count = (v: unknown): number => (typeof v === 'number' ? v : 0)
const activity = (w: MergeWord): number => count(w.seenCount) + count(w.knowCount) + count(w.learnCount)

/** Поле-отметка со своим временем: позднее изменение; без времени — отмечено, если отмечено хоть где-то. */
function mergeFlag(a: MergeWord, b: MergeWord, flag: 'isFavorite' | 'toLearn', at: 'fu' | 'lu'): [boolean, number] {
  const ta = time(a[at])
  const tb = time(b[at])
  if (ta === tb) return [Boolean(a[flag]) || Boolean(b[flag]), ta]
  return ta > tb ? [Boolean(a[flag]), ta] : [Boolean(b[flag]), tb]
}

export function mergeWord(a: MergeWord, b: MergeWord): MergeWord {
  const ta = time(a.u)
  const tb = time(b.u)
  const base = ta !== tb ? (ta > tb ? a : b) : activity(b) > activity(a) ? b : a
  const out: MergeWord = { ...base }
  const [isFavorite, fu] = mergeFlag(a, b, 'isFavorite', 'fu')
  const [toLearn, lu] = mergeFlag(a, b, 'toLearn', 'lu')
  out.isFavorite = isFavorite
  if (fu) out.fu = fu
  if (toLearn || lu || 'toLearn' in a || 'toLearn' in b) out.toLearn = toLearn
  if (lu) out.lu = lu
  return out
}

export function mergeProgress(a: unknown, b: unknown): MergeProgress {
  const left = isObject(a) ? a : {}
  const right = isObject(b) ? b : {}
  const out: MergeProgress = {}
  for (const key of new Set([...Object.keys(left), ...Object.keys(right)])) {
    const x = left[key]
    const y = right[key]
    if (isObject(x) && isObject(y)) out[key] = mergeWord(x, y)
    else if (isObject(x)) out[key] = x
    else if (isObject(y)) out[key] = y
  }
  return out
}

/** Прохождения уроков только растут — берём большее. */
export function mergePasses(a: unknown, b: unknown): { counts: Record<string, number>; seeded?: boolean } {
  const out: { counts: Record<string, number>; seeded?: boolean } = { counts: {} }
  for (const side of [a, b]) {
    if (!isObject(side)) continue
    if (side.seeded === true) out.seeded = true
    if (!isObject(side.counts)) continue
    for (const [lesson, n] of Object.entries(side.counts)) {
      if (typeof n === 'number' && n >= 1) out.counts[lesson] = Math.max(out.counts[lesson] ?? 0, Math.floor(n))
    }
  }
  return out
}

/** Настройки показа — целиком, более поздние. При равенстве — первые. */
export function mergePrefs(a: unknown, b: unknown): Record<string, unknown> {
  const left = isObject(a) ? a : {}
  const right = isObject(b) ? b : {}
  if (!Object.keys(left).length) return right
  return time(right.u) > time(left.u) ? right : left
}

/** Практика одного урока: попытки по фразам, путаницы, оценка, текущий подход и тренировка. */
export type PracticeRecord = {
  /** Время последнего изменения (мс). */
  u: number
  stats?: { h?: Record<string, string>; cx?: unknown[]; g?: string } | null
  session?: unknown
  focus?: unknown
}

/**
 * Попытки по фразам объединяются (решённое на любом устройстве не пропадает), остальное — из
 * более поздней записи. Если объединение дало больше, чем было в любой из записей, время
 * сдвигается вперёд: другое устройство увидит, что появилось новое.
 */
export function mergePractice(a: PracticeRecord | null | undefined, b: PracticeRecord | null | undefined): PracticeRecord {
  if (!isObject(a)) return (b ?? { u: 0 }) as PracticeRecord
  if (!isObject(b)) return a as PracticeRecord
  const [newer, older] = b.u > a.u ? [b, a] : [a, b]
  const h: Record<string, string> = { ...(newer.stats?.h ?? {}) }
  let added = false
  for (const [key, value] of Object.entries(older.stats?.h ?? {})) {
    if (h[key] === undefined) {
      h[key] = value
      added = true
    }
  }
  const g = newer.stats?.g || older.stats?.g
  const cx = newer.stats?.cx?.length ? newer.stats.cx : (older.stats?.cx ?? [])
  return {
    ...newer,
    u: added ? newer.u + 1 : newer.u,
    stats: { h, cx, ...(g ? { g } : {}) },
    session: newer.session ?? older.session ?? null,
    focus: newer.focus ?? null,
  }
}
