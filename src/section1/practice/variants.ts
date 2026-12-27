import type { Sentence } from './phrases'

/*
 * Другие верные ответы, которые можно вывести из основного по правилам: без «yo», «tú»…
 * (Yo trabajo → Trabajo), обратный порядок в вопросе (¿Usted trabaja? → ¿Trabaja usted?), слово
 * времени в начале или в конце, «aquí» сразу после глагола. В данных урока их не пишем: их
 * тысячи. Без импортов во время выполнения: файл читают и скрипты проверки в Node.
 *
 * Правило осторожное: если строение фразы непонятно, вариант не добавляется.
 */

type Token = { key: string; tail: string }

const PRONOUNS = new Set('yo tú él ella usted nosotros nosotras vosotros vosotras ellos ellas ustedes'.split(' '))
/** Эти местоимения можно опустить без потери смысла: лицо видно по форме глагола. */
const OMIT = new Set('yo tú nosotros nosotras vosotros vosotras'.split(' '))
const CLITICS = new Set('me te se lo la los las le les nos os'.split(' '))
const BEFORE_VERB = new Set('no nunca siempre ya también tampoco todavía'.split(' '))
const PREPS = new Set('a de en con por para sin sobre hasta desde entre hacia según'.split(' '))
const DETERMINERS = new Set(
  (
    'el la los las un una mi mis tu tus su sus nuestro nuestra nuestros nuestras vuestro vuestra vuestros vuestras ' +
    'este esta estos estas ese esa esos esas aquel aquella aquellos aquellas'
  ).split(' ')
)
const WH = new Set(
  'qué quién quiénes cuál cuáles cómo dónde adónde cuándo cuánto cuánta cuántos cuántas'.split(' ')
)
const BE = new Set('es son soy eres somos sois fue fueron era eran será serán'.split(' '))

const DAY = '(?:lunes|martes|miércoles|jueves|viernes|sábado|domingo)'
const TIME = new RegExp(
  '^(?:hoy|ayer|anteayer|mañana|pasado mañana|esta (?:noche|tarde|mañana|semana)|' +
    `el (?:próximo )?${DAY}|el ${DAY} (?:pasado|próximo)|` +
    '(?:el (?:mes|año)|la semana|el (?:verano|invierno|otoño)|la primavera) (?:pasad[oa]|próxim[oa]|que viene)|' +
    'en \\d{4}|hace (?:un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|mucho|muchos|pocos) \\S+|todos los días)$'
)

function tokensOf(s: Sentence): Token[] {
  return s.keys.map((key, i) => ({ key, tail: /[,;:]+$/.exec(s.words[i] ?? '')?.[0] ?? '' }))
}

function build(from: Sentence, tokens: Token[]): Sentence {
  const words = tokens.map((t, i) => (i === 0 ? t.key[0]!.toUpperCase() + t.key.slice(1) : t.key) + t.tail)
  return { open: from.open, close: from.close, words, keys: tokens.map((t) => t.key) }
}

const wordKey = (t: Token[]): string => t.map((x) => x.key).join(' ')

/** Первый глагол от позиции i, если перед ним только «no», «siempre», «me», «lo»… Иначе −1. */
function verbFrom(keys: string[], i: number, verbs: ReadonlySet<string>): number {
  let j = i
  while (j < keys.length && BEFORE_VERB.has(keys[j]!)) j++
  while (j < keys.length && CLITICS.has(keys[j]!)) j++
  return j < keys.length && verbs.has(keys[j]!) ? j : -1
}

/** Единственное местоимение-подлежащее: его место или −1. */
function subjectAt(keys: string[]): number {
  const at = keys.flatMap((k, i) => (PRONOUNS.has(k) ? [i] : []))
  if (at.length !== 1) return -1
  const i = at[0]!
  const prev = keys[i - 1]
  if (prev && (PREPS.has(prev) || prev === 'y' || prev === 'o' || prev === 'que' || prev === 'como' || BE.has(prev))) return -1
  if (keys[i + 1] === 'y' || keys[i + 1] === 'o' || keys[i + 1] === 'mismo' || keys[i + 1] === 'misma') return -1
  return i
}

/** Вопросительное слово: место последнего слова вопроса («por qué», «a qué hora») или −1. */
function whAt(keys: string[]): number {
  for (let i = 0; i < Math.min(3, keys.length); i++) if (WH.has(keys[i]!)) return i
  return -1
}

/** «¿Dónde tú trabajas?» — так говорят на Карибах; в Испании это ошибка. */
export function isCaribbean(s: Sentence, verbs: ReadonlySet<string>): boolean {
  if (s.open !== '¿') return false
  const wh = whAt(s.keys)
  if (wh < 0) return false
  const at = s.keys.findIndex((k, i) => i > wh && PRONOUNS.has(k) && !PREPS.has(s.keys[i - 1]!))
  return at > wh && !s.keys.slice(wh + 1, at).some((k) => verbs.has(k)) && verbFrom(s.keys, at + 1, verbs) > 0
}

/** Формы глаголов урока: слова, которые стоят сразу за местоимением-подлежащим. */
export function verbForms(list: readonly Sentence[]): Set<string> {
  const out = new Set<string>()
  for (const { keys } of list) {
    keys.forEach((k, i) => {
      if (!PRONOUNS.has(k) || PREPS.has(keys[i - 1] ?? '') || keys[i + 1] === 'y') return
      let j = i + 1
      while (j < keys.length && (BEFORE_VERB.has(keys[j]!) || CLITICS.has(keys[j]!))) j++
      const v = keys[j]
      // Форма глагола кончается на гласную, -s, -n или -y; «y», «que», имена и предлоги — не глагол.
      if (v && v.length > 1 && /[aeoáéíóúinsy]$/.test(v) && !PREPS.has(v) && !WH.has(v) && v === v.toLowerCase()) {
        // После обратного порядка («¿Trabaja usted aquí?») дальше стоит уже не глагол.
        if (i === 0 || !out.has(keys[i - 1]!)) out.add(v)
      }
    })
  }
  for (const no of ['aquí', 'allí', 'bien', 'mal', 'mucho', 'mucha', 'poco', 'casa', 'que', 'muy', 'como', 'si']) {
    if (no !== 'como' || !list.some((s) => s.keys.join(' ').startsWith('yo como'))) out.delete(no)
  }
  return out
}

type Step = (t: Token[], s: Sentence, verbs: ReadonlySet<string>) => Token[][]

const keysOf = (t: Token[]): string[] => t.map((x) => x.key)
const plain = (t: Token[]): boolean => t.every((x) => !x.tail)

/** Yo trabajo → Trabajo; ¿Qué quieres tú? → ¿Qué quieres? */
const omitPronoun: Step = (t, _s, verbs) => {
  const keys = keysOf(t)
  const i = subjectAt(keys)
  if (i < 0 || !OMIT.has(keys[i]!) || t[i]!.tail) return []
  const next = keys[i + 1]
  if ((next === 'también' || next === 'tampoco') && verbFrom(keys, i + 1, verbs) < 0) return []
  if (verbFrom(keys, i + 1, verbs) < 0 && !verbs.has(keys[i - 1] ?? '')) return []
  return [t.filter((_, j) => j !== i)]
}

/** Сколько слов в начале — подлежащее: местоимение, имя или «el/mi + слово». 0 — непонятно. */
function leadingSubject(keys: string[], verbs: ReadonlySet<string>): number {
  if (!keys.length) return 0
  if (PRONOUNS.has(keys[0]!)) return subjectAt(keys) === 0 && verbFrom(keys, 1, verbs) > 0 ? 1 : 0
  const isName = (k: string | undefined): boolean => !!k && k[0] !== k[0]!.toLowerCase()
  if (isName(keys[0])) {
    const n = keys[1] === 'y' && isName(keys[2]) ? 3 : 1
    return verbFrom(keys, n, verbs) > 0 ? n : 0
  }
  if (DETERMINERS.has(keys[0]!)) {
    for (const n of [2, 3]) {
      if (n === 3 && (PREPS.has(keys[2] ?? '') || BEFORE_VERB.has(keys[2] ?? '') || CLITICS.has(keys[2] ?? ''))) return 0
      if (verbFrom(keys, n, verbs) > 0) return n
    }
  }
  return 0
}

/** ¿Usted trabaja aquí? → ¿Trabaja usted aquí?, ¿Trabaja aquí usted? */
const invert: Step = (t, s, verbs) => {
  if (s.open !== '¿' || !plain(t)) return []
  const keys = keysOf(t)
  const wh = whAt(keys)
  if (wh < 0) {
    const n = leadingSubject(keys, verbs)
    if (!n) return []
    const v = verbFrom(keys, n, verbs)
    const subject = t.slice(0, n)
    const verb = t.slice(n, v + 1)
    const rest = t.slice(v + 1)
    const out = [[...verb, ...subject, ...rest]]
    if (rest.length > 0 && rest.length <= 2) out.push([...verb, ...rest, ...subject])
    return out
  }
  // ¿Dónde trabaja usted ahora? ↔ ¿Dónde trabaja ahora usted?
  const i = subjectAt(keys)
  if (i <= wh || !verbs.has(keys[i - 1]!)) return []
  const rest = t.slice(i + 1)
  if (!rest.length || rest.length > 2) return []
  return [[...t.slice(0, i), ...rest, t[i]!]]
}

/** Trabajé en casa ayer ↔ Ayer trabajé en casa. */
const moveTime: Step = (t, s, verbs) => {
  const keys = keysOf(t)
  if (!plain(t) || s.open === '¡' || whAt(keys) >= 0 || keys.includes('que') || keys.includes('y') || keys.includes('pero')) return []
  const out: Token[][] = []
  for (let n = 4; n >= 1; n--) {
    if (keys.length <= n) continue
    const before = keys[keys.length - n - 1]!
    if (TIME.test(keys.slice(-n).join(' ')) && !PREPS.has(before) && !DETERMINERS.has(before) && !BE.has(before)) {
      if (!TIME.test(keys.slice(0, 2).join(' ')) && !TIME.test(keys[0]!)) out.push([...t.slice(-n), ...t.slice(0, -n)])
      break
    }
  }
  for (let n = 4; n >= 1; n--) {
    if (keys.length <= n) continue
    if (TIME.test(keys.slice(0, n).join(' '))) {
      const rest = keys.slice(n)
      const from = leadingSubject(rest, verbs)
      const v = verbFrom(rest, from, verbs)
      if (v >= 0 && !BE.has(rest[v]!) && !TIME.test(rest.at(-1)!)) out.push([...t.slice(n), ...t.slice(0, n)])
      break
    }
  }
  return out
}

/** Compro pan aquí → Compro aquí pan; Tomo café contigo → Tomo contigo café. */
const moveHere: Step = (t, _s, verbs) => {
  const keys = keysOf(t)
  const last = keys.at(-1)!
  if (!plain(t) || !['aquí', 'conmigo', 'contigo'].includes(last) || PREPS.has(keys.at(-2) ?? '')) return []
  const v = keys.findIndex((k) => verbs.has(k))
  if (v < 0 || v >= keys.length - 2) return []
  const middle = keys.slice(v + 1, -1)
  if (middle.some((k) => /[aei]r(me|te|lo|la|se)?$/.test(k) || k === 'que' || k === 'y' || PRONOUNS.has(k) || PREPS.has(k))) return []
  return [[...t.slice(0, v + 1), t.at(-1)!, ...t.slice(v + 1, -1)]]
}

const STEPS: Step[] = [omitPronoun, invert, moveTime, moveHere]
const MAX_VARIANTS = 24

/** Верные ответы, выведенные из данных, без повторов и без самих данных. */
export function autoVariants(given: readonly Sentence[], verbs: ReadonlySet<string>): Sentence[] {
  const main = given[0]
  if (!main) return []
  const seen = new Set(given.map((s) => s.keys.join(' ')))
  const out: Sentence[] = []
  let layer = given.map(tokensOf)
  for (let depth = 0; depth < 3 && layer.length; depth++) {
    const next: Token[][] = []
    for (const t of layer) {
      for (const step of STEPS) {
        for (const v of step(t, main, verbs)) {
          const k = wordKey(v)
          if (!v.length || seen.has(k)) continue
          seen.add(k)
          next.push(v)
          out.push({ ...build(main, v), auto: true })
          if (out.length >= MAX_VARIANTS) return out
        }
      }
    }
    layer = next
  }
  return out
}
