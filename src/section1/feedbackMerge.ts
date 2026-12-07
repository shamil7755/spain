/**
 * Сведение двух наборов отметок «переделать» (этот телефон и сервер).
 *
 * Зачем: у каждого места, где открыто приложение (Telegram, значок на экране «Домой»,
 * браузер), своё локальное хранилище, а на сервер набор уходит целиком. Без сведения
 * последний отправивший затирал отметки остальных, а свежая установка — вообще все.
 *
 * Правило: по каждой отметке побеждает более позднее действие. Снятие отметки тоже
 * хранится (поле *Off со временем) — иначе снятая отметка «воскресала» бы с другого
 * устройства, где она ещё стоит.
 */

export type FeedbackKind = 'image' | 'audio'

export type Mark = {
  lesson: number
  es: string
  /** Когда поставили отметку (ISO). Есть поле — отметка стоит. */
  image?: string
  audio?: string
  /** Когда отметку сняли (ISO). */
  imageOff?: string
  audioOff?: string
}

export type Marks = Record<string, Mark>

const KINDS: FeedbackKind[] = ['image', 'audio']

export function offKey(kind: FeedbackKind): 'imageOff' | 'audioOff' {
  return kind === 'image' ? 'imageOff' : 'audioOff'
}

type State = { on: boolean; at: string } | null

function isMark(value: unknown): value is Mark {
  return typeof value === 'object' && value !== null
}

function stateOf(mark: Mark | undefined, kind: FeedbackKind): State {
  if (!isMark(mark)) return null
  const on = typeof mark[kind] === 'string' ? mark[kind] : undefined
  const offValue = mark[offKey(kind)]
  const off = typeof offValue === 'string' ? offValue : undefined
  if (on && off) return on >= off ? { on: true, at: on } : { on: false, at: off }
  if (on) return { on: true, at: on }
  if (off) return { on: false, at: off }
  return null
}

/** Время в ISO от toISOString() сравнивается как строка. При равенстве остаётся первое. */
function later(a: State, b: State): State {
  if (!a) return b
  if (!b) return a
  return b.at > a.at ? b : a
}

export function mergeMarks(a: Marks, b: Marks): Marks {
  const out: Marks = {}
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const base = isMark(a[key]) ? a[key] : b[key]
    if (!isMark(base)) continue

    const mark: Mark = { lesson: base.lesson, es: base.es }
    let hasState = false
    for (const kind of KINDS) {
      const state = later(stateOf(a[key], kind), stateOf(b[key], kind))
      if (!state) continue
      hasState = true
      if (state.on) mark[kind] = state.at
      else mark[offKey(kind)] = state.at
    }
    if (hasState) out[key] = mark
  }
  return out
}

function canonical(marks: Marks): string {
  return JSON.stringify(
    Object.keys(marks)
      .sort()
      .map((key) => {
        const m = marks[key]!
        return [key, m.lesson, m.es, m.image ?? '', m.audio ?? '', m.imageOff ?? '', m.audioOff ?? '']
      }),
  )
}

export function sameMarks(a: Marks, b: Marks): boolean {
  return canonical(a) === canonical(b)
}
