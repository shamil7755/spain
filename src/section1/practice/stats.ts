import type { LessonPractice } from './types'
import { shuffle, type ParsedPhrase, type Rand, type Sentence } from './phrases'

/*
 * Разбор ошибок практики: по каждой фразе — последние попытки (с ошибкой или чисто),
 * по словам — с чем путаешь (нужно «hablas», нажал «habla»). Из этого — слабые места урока:
 * темы грамматики, лица (я, ты, Вы…), глаголы и виды фраз, где ошибок больше всего.
 * Старые попытки вытесняются новыми: исправился — тема уходит из слабых.
 * По этим же попыткам видно, какие фразы ещё не попадались: подход набирается из них.
 */

/** Попытки урока — в своём ключе: «…-v2:1», «…-v2:2» (их много, записывать всё сразу не нужно). */
export const STATS_KEY = 'mnemonic-practice-stats-v2:'

let saveListener: ((lessonNumber: number) => void) | null = null

/** Подписка на изменения практики урока — для синхронизации с сервером. */
export function onPracticeSaved(listener: ((lessonNumber: number) => void) | null): void {
  saveListener = listener
}

export function practiceSaved(lessonNumber: number): void {
  saveListener?.(lessonNumber)
}

/** Прошлая версия: попытки по номерам 100 основных фраз. */
const OLD_STATS_KEY = 'mnemonic-practice-stats-v1'
/** Сколько последних попыток помнить по фразе. */
const HISTORY = 4
/** Сколько последних путаниц помнить. */
const CONFUSIONS = 80

export type LessonStats = {
  /** Фраза (испанский ответ) → последние попытки: «1» — с ошибкой, «0» — без. */
  h: Record<string, string>
  /** Последние путаницы: [нужно, нажал]. */
  cx: [string, string][]
  /** Последние ответы урока с первой попытки (до GRADE_OF): «1» — с ошибкой, «0» — без. Для оценки. */
  g?: string
}

/** Оценка урока — по стольким последним ответам. */
export const GRADE_OF = 100

/** Запомнить ответ с первой попытки для оценки урока. */
export function recordGrade(stats: LessonStats, errors: number): void {
  stats.g = ((stats.g ?? '') + (errors > 0 ? '1' : '0')).slice(-GRADE_OF)
}

/**
 * Оценка урока по 5-балльной шкале с шагом 0,1: ответы без ошибок из последних 100 × 5 / 100.
 * Видна сразу: не начат — 0,0; каждый верный ответ — +0,05 (80 верных из 100 → 4,0).
 * После 100 ответов считаются последние 100. answered — сколько ответов учтено (до 100).
 */
export function lessonGrade(lessonNumber: number): { grade: number; answered: number } {
  let g = ''
  try {
    const s = JSON.parse(localStorage.getItem(STATS_KEY + lessonNumber) ?? 'null') as Partial<LessonStats> | null
    if (typeof s?.g === 'string') g = s.g.slice(-GRADE_OF)
  } catch {
    /* нет данных — 0,0 */
  }
  const clean = [...g].filter((c) => c === '0').length
  return { grade: Math.round((clean / GRADE_OF) * 50) / 10, answered: g.length }
}

function loadMap(key: string): Record<string, unknown> {
  try {
    const raw = JSON.parse(localStorage.getItem(key) ?? '{}') as unknown
    return raw && typeof raw === 'object' ? (raw as Record<string, unknown>) : {}
  } catch {
    return {}
  }
}

function valid(s: unknown): s is LessonStats {
  const x = s as Partial<LessonStats> | undefined
  return !!x && typeof x.h === 'object' && x.h !== null && Array.isArray(x.cx)
}

/**
 * Попытки урока. old — подпись и ключи 100 основных фраз: если есть только попытки прошлой
 * версии (по номерам фраз), они переносятся.
 */
export function loadStats(lessonNumber: number, old?: { sig: string; keys: string[] }): LessonStats {
  let s: unknown
  try {
    s = JSON.parse(localStorage.getItem(STATS_KEY + lessonNumber) ?? 'null')
  } catch {
    s = null
  }
  if (valid(s)) return s
  const prev = loadMap(OLD_STATS_KEY)[lessonNumber] as (LessonStats & { sig?: string }) | undefined
  if (old && valid(prev) && prev.sig === old.sig) {
    const h: Record<string, string> = {}
    for (const [i, v] of Object.entries(prev.h)) {
      const key = old.keys[Number(i)]
      if (key && typeof v === 'string') h[key] = v
    }
    return { h, cx: prev.cx.slice(-CONFUSIONS) }
  }
  return { h: {}, cx: [] }
}

export function saveStats(lessonNumber: number, stats: LessonStats): void {
  try {
    localStorage.setItem(STATS_KEY + lessonNumber, JSON.stringify(stats))
  } catch {
    /* ignore */
  }
  practiceSaved(lessonNumber)
}

export function recordAttempt(stats: LessonStats, key: string, errors: number): void {
  stats.h[key] = ((stats.h[key] ?? '') + (errors > 0 ? '1' : '0')).slice(-HISTORY)
}

export function recordConfusion(stats: LessonStats, need: string, got: string): void {
  stats.cx.push([need, got])
  if (stats.cx.length > CONFUSIONS) stats.cx.splice(0, stats.cx.length - CONFUSIONS)
}

const triesOf = (stats: LessonStats, p: ParsedPhrase): number => (stats.h[p.key] ?? '').length

export type Group = 'topic' | 'who' | 'kind' | 'verb'

export const GROUP_TITLE: Record<Group, string> = {
  topic: 'Темы урока',
  who: 'Кто делает',
  kind: 'Вид фразы',
  verb: 'Глаголы',
}

const WHO_TITLE: Record<string, string> = {
  yo: 'я — yo',
  tú: 'ты — tú',
  él: 'он — él',
  ella: 'она — ella',
  usted: 'Вы, одному — usted',
  nosotros: 'мы — nosotros',
  nosotras: 'мы, женщины — nosotras',
  vosotros: 'вы, друзьям — vosotros',
  vosotras: 'вы, подругам — vosotras',
  ellos: 'они — ellos',
  ellas: 'они, женщины — ellas',
  ustedes: 'Вы, нескольким — ustedes',
}

/** Как часто лицо попадается в подходе: редкие формы — реже (как в живой речи). */
const WHO_WEIGHT: Record<string, number> = {
  yo: 1.4,
  nosotras: 0.5,
  vosotros: 0.7,
  vosotras: 0.4,
  ellas: 0.6,
  ustedes: 0.8,
}

export type PhraseKind = 'yes' | 'no' | 'q' | 'cmd'

const KIND_TITLE: Record<PhraseKind, string> = {
  yes: 'Утверждения',
  no: 'Отрицания',
  q: 'Вопросы',
  cmd: 'Команды',
}

export function phraseKind(s: Sentence): PhraseKind {
  if (s.open === '¿') return 'q'
  if (s.open === '¡') return 'cmd'
  if (s.keys.includes('no')) return 'no'
  return 'yes'
}

export type StatItem = {
  id: string
  group: Group
  title: string
  /** Раздел теории с правилом (для тем). */
  section?: string
  /** Все фразы этой ветки (номера в наборе урока). */
  phrases: number[]
  tries: number
  errs: number
  rate: number
  weak: boolean
}

export type Analysis = {
  /** Сколько фраз решали хоть раз и сколько из них — с ошибкой в последний раз. */
  tried: number
  shaky: number
  items: StatItem[]
  weak: StatItem[]
  confusions: { need: string; got: string; n: number }[]
}

/** Слабое место: хотя бы 3 попытки, 2 ошибки и ошибка в каждой четвёртой попытке. */
function isWeak(tries: number, errs: number): boolean {
  return tries >= 3 && errs >= 2 && errs / tries >= 0.25
}

export function analyze(phrases: ParsedPhrase[], practice: LessonPractice, stats: LessonStats): Analysis {
  const items = new Map<string, StatItem>()
  const item = (group: Group, key: string, title: string, section?: string): StatItem => {
    const id = `${group}:${key}`
    let it = items.get(id)
    if (!it) {
      it = { id, group, title, section, phrases: [], tries: 0, errs: 0, rate: 0, weak: false }
      items.set(id, it)
    }
    return it
  }
  const topicTitle = new Map(practice.topics.map((t) => [t.id, t]))
  let tried = 0
  let shaky = 0
  for (const p of phrases) {
    const h = stats.h[p.key] ?? ''
    const tries = h.length
    const errs = [...h].filter((c) => c === '1').length
    if (tries) tried++
    if (h.endsWith('1')) shaky++
    const owners: StatItem[] = []
    for (const t of p.phrase.topics ?? []) {
      const topic = topicTitle.get(t)
      if (topic) owners.push(item('topic', t, topic.title, topic.section))
    }
    const who = p.phrase.who
    if (who) owners.push(item('who', who, WHO_TITLE[who] ?? who))
    const kind = phraseKind(p.answers[0]!)
    owners.push(item('kind', kind, KIND_TITLE[kind]))
    if (p.phrase.verb) owners.push(item('verb', p.phrase.verb, p.phrase.verb))
    for (const it of owners) {
      it.phrases.push(p.index)
      it.tries += tries
      it.errs += errs
    }
  }
  const all = [...items.values()]
  for (const it of all) {
    it.rate = it.tries ? it.errs / it.tries : 0
    // Ветка из всех фраз урока — не «слабое место», а просто общий уровень.
    it.weak = isWeak(it.tries, it.errs) && it.phrases.length < phrases.length
  }
  const byRate = (a: StatItem, b: StatItem): number => b.rate - a.rate || b.errs - a.errs
  // Слабые места: сначала ветки грамматики, потом лица, вид фразы и глаголы.
  const order: Group[] = ['topic', 'who', 'kind', 'verb']
  const weak = all
    .filter((it) => it.weak)
    .sort((a, b) => order.indexOf(a.group) - order.indexOf(b.group) || byRate(a, b))

  const counts = new Map<string, { need: string; got: string; n: number }>()
  for (const [need, got] of stats.cx) {
    const key = `${need}\u0000${got}`
    const c = counts.get(key) ?? { need, got, n: 0 }
    c.n++
    counts.set(key, c)
  }
  const confusions = [...counts.values()].sort((a, b) => b.n - a.n).slice(0, 6)
  return { tried, shaky, items: all.sort(byRate), weak, confusions }
}

/**
 * n фраз, в которых меньше всего попыток (сначала — ни одной), в случайном порядке;
 * лица — в той же доле, что в уроке, а редкие (vosotras, nosotras…) ещё реже.
 */
function leastTried(list: ParsedPhrase[], n: number, stats: LessonStats, rand: Rand): ParsedPhrase[] {
  if (n <= 0 || !list.length) return []
  const whoOf = (p: ParsedPhrase): string => p.phrase.who ?? ''
  const weight = (p: ParsedPhrase): number => WHO_WEIGHT[whoOf(p)] ?? 1
  const sorted = list
    .map((p) => ({ p, t: triesOf(stats, p), k: Math.pow(rand(), 1 / weight(p)) }))
    .sort((a, b) => a.t - b.t || b.k - a.k)
    .map((x) => x.p)
  const share = new Map<string, number>()
  for (const p of list) share.set(whoOf(p), (share.get(whoOf(p)) ?? 0) + weight(p))
  const total = [...share.values()].reduce((a, b) => a + b, 0)
  const cap = (who: string): number => Math.ceil((n * (share.get(who) ?? 0)) / Math.max(1e-9, total))
  // Глаголы — вперемешку: один глагол не больше чем вдвое чаще своей доли в уроке.
  const verbOf = (p: ParsedPhrase): string => p.phrase.verb ?? ''
  const verbCount = new Map<string, number>()
  for (const p of list) verbCount.set(verbOf(p), (verbCount.get(verbOf(p)) ?? 0) + 1)
  const verbCap = (verb: string): number =>
    verb ? Math.ceil((2 * n * (verbCount.get(verb) ?? 0)) / list.length) + 1 : Number.POSITIVE_INFINITY
  const used = new Map<string, number>()
  const usedVerb = new Map<string, number>()
  const out: ParsedPhrase[] = []
  const skipped: ParsedPhrase[] = []
  for (const p of sorted) {
    if (out.length >= n) break
    const who = whoOf(p)
    const verb = verbOf(p)
    const c = used.get(who) ?? 0
    const v = usedVerb.get(verb) ?? 0
    if (c < cap(who) && v < verbCap(verb)) {
      out.push(p)
      used.set(who, c + 1)
      usedVerb.set(verb, v + 1)
    } else skipped.push(p)
  }
  for (const p of skipped) {
    if (out.length >= n) break
    out.push(p)
  }
  return out
}

/**
 * Фразы на подход: сначала основные, которых ещё не было (первый подход — это они), потом те,
 * что ещё не попадались, а когда новых нет — те, что попадались реже всего.
 */
export function pickPortion(phrases: ParsedPhrase[], stats: LessonStats, size: number, rand: Rand = Math.random): string[] {
  const freshCore = shuffle(
    phrases.filter((p) => p.core && triesOf(stats, p) === 0),
    rand
  ).slice(0, size)
  const taken = new Set(freshCore)
  const rest = leastTried(
    phrases.filter((p) => !taken.has(p)),
    size - freshCore.length,
    stats,
    rand
  )
  return shuffle([...freshCore, ...rest], rand).map((p) => p.key)
}

/**
 * Фразы для тренировки, в том порядке, в каком их спросить: сначала те, где ошибался
 * (в случайном порядке), потом новые фразы тех же веток — чтобы тренировать правило, а не
 * заучивать одни и те же фразы.
 */
export function focusPhrases(
  items: StatItem[],
  phrases: ParsedPhrase[],
  stats: LessonStats,
  limit = 40,
  rand: Rand = Math.random
): string[] {
  const set = new Set<number>()
  for (const it of items) for (const i of it.phrases) set.add(i)
  const list = [...set].map((i) => phrases[i]).filter((p): p is ParsedPhrase => !!p)
  const hadErrors = (p: ParsedPhrase): boolean => (stats.h[p.key] ?? '').includes('1')
  const errors = shuffle(list.filter(hadErrors), rand)
  const firstErrors = errors.slice(0, Math.ceil(limit * 0.6))
  const fresh = leastTried(
    list.filter((p) => !hadErrors(p)),
    limit - firstErrors.length,
    stats,
    rand
  )
  const out = [...firstErrors, ...shuffle(fresh, rand)]
  for (const p of errors.slice(firstErrors.length)) {
    if (out.length >= limit) break
    out.push(p)
  }
  return out.slice(0, limit).map((p) => p.key)
}

/** Фразы, где последняя попытка была с ошибкой. */
export function shakyPhrases(phrases: ParsedPhrase[], stats: LessonStats): string[] {
  return phrases.filter((p) => (stats.h[p.key] ?? '').endsWith('1')).map((p) => p.key)
}
