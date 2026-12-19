import type { LessonPractice, Phrase, PhraseKind, PracticePerson, PracticeVerb } from './types'

/*
 * Фразы практики из данных урока. Без импортов во время выполнения: этот файл запускается
 * и в Node (подсчёт фраз для озвучки), и в приложении.
 */

export type Rand = () => number

export function shuffle<T>(items: readonly T[], rand: Rand = Math.random): T[] {
  const a = [...items]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1))
    ;[a[i], a[j]] = [a[j]!, a[i]!]
  }
  return a
}

export function capitalize(text: string): string {
  return text ? text[0]!.toUpperCase() + text.slice(1) : text
}

/** Форма глагола на -ar: основа + окончание лица («trabaj» + «amos»). */
export function verbForm(practice: LessonPractice, verb: PracticeVerb, end: number): string {
  return verb.es.slice(0, -2) + (practice.endings[end] ?? '')
}

function phraseOf(practice: LessonPractice, verb: PracticeVerb, person: PracticePerson, kind: PhraseKind): Phrase {
  const neg = kind === 'no'
  const q = kind === 'q'
  const words = [capitalize(person.es), ...(neg ? ['no'] : []), verbForm(practice, verb, person.end)]
  const ru = `${capitalize(person.ru)} ${neg ? 'не ' : ''}${verb.ru[person.form] ?? ''}${q ? '?' : '.'}`
  return {
    id: `${verb.es}/${person.es}/${kind}`,
    kind,
    verb: verb.es,
    person: person.es,
    weight: person.weight ?? 1,
    ru,
    hint: person.hint,
    words,
    es: `${q ? '¿' : ''}${words.join(' ')}${q ? '?' : '.'}`,
  }
}

/** Все фразы урока: каждый глагол × каждое лицо × утверждение, отрицание, вопрос. */
export function allPhrases(practice: LessonPractice): Phrase[] {
  const out: Phrase[] = []
  for (const verb of practice.verbs) {
    for (const person of practice.persons) {
      out.push(phraseOf(practice, verb, person, 'yes'), phraseOf(practice, verb, person, 'no'))
      if (!person.noQuestion) out.push(phraseOf(practice, verb, person, 'q'))
    }
  }
  return out
}

/** С какими окончаниями путают: yo -o ↔ -a, -as; nosotros -amos ↔ -an, -áis… */
const CONFUSED: Record<number, number[]> = {
  0: [2, 1],
  1: [2, 4],
  2: [1, 5],
  3: [5, 4],
  4: [1, 3],
  5: [2, 4],
}

/** Вежливое «Вы»: путают с формой «вы» (vosotros) и с «ты». */
const CONFUSED_POLITE: Record<string, number[]> = {
  usted: [1, 4],
  ustedes: [4, 2],
}

/** С какими окончаниями (номера в endings) путают окончание этого лица. */
export function confusedEnds(person: PracticePerson): number[] {
  return CONFUSED_POLITE[person.es] ?? CONFUSED[person.end] ?? []
}

/**
 * Лишние слова к фразе: две другие формы того же глагола, чужое местоимение и иногда «no».
 * Ни одно не годится в ответ: у местоимения другое окончание («Ellas» к «Ellos» не дают —
 * по-русски оба «они»).
 */
export function distractors(practice: LessonPractice, phrase: Phrase, rand: Rand = Math.random): string[] {
  const verb = practice.verbs.find((v) => v.es === phrase.verb)
  const person = practice.persons.find((p) => p.es === phrase.person)
  if (!verb || !person) return []
  const out: string[] = []
  for (const end of confusedEnds(person)) {
    const form = verbForm(practice, verb, end)
    if (!phrase.words.includes(form) && !out.includes(form)) out.push(form)
  }
  const others = practice.persons.filter((p) => p.end !== person.end)
  const other = others[Math.floor(rand() * others.length)]
  if (other) out.push(capitalize(other.es))
  if (phrase.kind !== 'no' && rand() < 0.35) out.push('no')
  return out
}

/**
 * Фразы на один подход: разные глаголы, виды (утверждение, отрицание, вопрос) поровну,
 * сначала те, что ещё не попадались (seen пополняется). Когда новые кончились — по кругу.
 */
export function pickRound(
  all: readonly Phrase[],
  count: number,
  kinds: readonly PhraseKind[],
  seen: Set<string>,
  rand: Rand = Math.random
): Phrase[] {
  const pool = all.filter((p) => kinds.includes(p.kind))
  let fresh = pool.filter((p) => !seen.has(p.id))
  if (fresh.length < count) {
    for (const p of pool) seen.delete(p.id)
    fresh = pool
  }
  // Случайный порядок с весами: у фразы с весом w ключ rand^(1/w), больший ключ — раньше.
  const order = fresh
    .map((p) => ({ p, key: Math.pow(rand(), 1 / Math.max(0.05, p.weight)) }))
    .sort((a, b) => b.key - a.key)
    .map((x) => x.p)
  const out: Phrase[] = []
  const verbs = new Set<string>()
  const perKind = new Map<PhraseKind, number>()
  const maxPerKind = Math.ceil(count / Math.max(1, kinds.length))
  for (const p of order) {
    if (out.length >= count) break
    if (verbs.has(p.verb) || (perKind.get(p.kind) ?? 0) >= maxPerKind) continue
    out.push(p)
    verbs.add(p.verb)
    perKind.set(p.kind, (perKind.get(p.kind) ?? 0) + 1)
  }
  for (const p of order) {
    if (out.length >= count) break
    if (!out.includes(p)) out.push(p)
  }
  for (const p of out) seen.add(p.id)
  return shuffle(out, rand)
}
