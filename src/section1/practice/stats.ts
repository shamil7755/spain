import type { LessonPractice } from './types'
import { shuffle, type ParsedPhrase, type Sentence } from './phrases'

/*
 * Разбор ошибок практики: по каждой фразе — последние попытки (с ошибкой или чисто),
 * по словам — с чем путаешь (нужно «hablas», нажал «habla»). Из этого — слабые места урока:
 * темы грамматики, лица (я, ты, Вы…), глаголы и виды фраз, где ошибок больше всего.
 * Старые попытки вытесняются новыми: исправился — тема уходит из слабых.
 */

const STATS_KEY = 'mnemonic-practice-stats-v1'
/** Сколько последних попыток помнить по фразе. */
const HISTORY = 4
/** Сколько последних путаниц помнить. */
const CONFUSIONS = 80

export type LessonStats = {
  sig: string
  /** Номер фразы → последние попытки: «1» — с ошибкой, «0» — без. */
  h: Record<string, string>
  /** Последние путаницы: [нужно, нажал]. */
  cx: [string, string][]
}

function loadAll(): Record<string, LessonStats> {
  try {
    const raw = JSON.parse(localStorage.getItem(STATS_KEY) ?? '{}') as unknown
    return raw && typeof raw === 'object' ? (raw as Record<string, LessonStats>) : {}
  } catch {
    return {}
  }
}

export function loadStats(lessonNumber: number, sig: string): LessonStats {
  const s = loadAll()[lessonNumber]
  if (!s || s.sig !== sig || typeof s.h !== 'object' || !Array.isArray(s.cx)) return { sig, h: {}, cx: [] }
  return s
}

export function saveStats(lessonNumber: number, stats: LessonStats): void {
  try {
    localStorage.setItem(STATS_KEY, JSON.stringify({ ...loadAll(), [lessonNumber]: stats }))
  } catch {
    /* ignore */
  }
}

export function recordAttempt(stats: LessonStats, index: number, errors: number): void {
  const key = String(index)
  stats.h[key] = ((stats.h[key] ?? '') + (errors > 0 ? '1' : '0')).slice(-HISTORY)
}

export function recordConfusion(stats: LessonStats, need: string, got: string): void {
  stats.cx.push([need, got])
  if (stats.cx.length > CONFUSIONS) stats.cx.splice(0, stats.cx.length - CONFUSIONS)
}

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
  /** Все фразы этой ветки. */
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
    const h = stats.h[String(p.index)] ?? ''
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
 * Фразы для тренировки, в том порядке, в каком их спросить: сначала те, где ошибался
 * (в случайном порядке), потом остальные из тех же веток (тоже вперемешку).
 */
export function focusPhrases(items: StatItem[], stats: LessonStats, limit = 40): number[] {
  const set = new Set<number>()
  for (const it of items) for (const i of it.phrases) set.add(i)
  const ids = [...set]
  const hadErrors = (i: number): boolean => (stats.h[String(i)] ?? '').includes('1')
  const first = shuffle(ids.filter(hadErrors))
  const rest = shuffle(ids.filter((i) => !hadErrors(i)))
  return [...first, ...rest].slice(0, limit)
}

/** Фразы, где последняя попытка была с ошибкой. */
export function shakyPhrases(phrases: ParsedPhrase[], stats: LessonStats): number[] {
  return phrases.filter((p) => (stats.h[String(p.index)] ?? '').endsWith('1')).map((p) => p.index)
}
