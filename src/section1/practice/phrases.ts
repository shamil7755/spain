import type { LessonPractice, PracticePhrase } from './types'
import { autoVariants, isCaribbean, verbForms } from './variants.ts'

/*
 * Разбор фраз практики на слова-плитки. Импортирует только variants.ts (с расширением):
 * файл читают и скрипты проверки в Node.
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

/** Имена и страны: с большой буквы и на плитке. Остальные слова в начале фразы — с маленькой. */
const KNOWN_PROPER = new Set(
  (
    'María José Juan Pedro Ana Carlos Lucía Elena Pablo Marta Luis Sofía Miguel Carmen Antonio Laura Javier ' +
    'Isabel Manuel Teresa Diego Rosa Andrés Paula Jorge Clara Raúl Alicia Tomás Inés Sergio Pilar Óscar ' +
    'Madrid Barcelona Sevilla Valencia Málaga Granada Toledo España Rusia México Moscú Perú Cuba Argentina ' +
    'Colombia Chile Londres París Roma Europa América Tokio Lima Inglaterra Francia Italia Alemania Japón China'
  ).split(' ')
)

export type Sentence = {
  /** Знак в начале: ¿ или ¡ (или пусто). */
  open: '' | '¿' | '¡'
  /** Знак в конце: ? ! или точка. */
  close: '.' | '?' | '!'
  /** Слова, как в строке ответа: «Sí,», «Yo», «como». */
  words: string[]
  /** Те же слова, как на плитках: без запятой, первое — с маленькой буквы (кроме имён). */
  keys: string[]
  /** Вариант выведен по правилам (variants.ts), а не записан в данных урока. */
  auto?: boolean
}

function lowerFirst(word: string): string {
  return word ? word[0]!.toLowerCase() + word.slice(1) : word
}

function isUpper(word: string): boolean {
  return !!word && word[0] !== word[0]!.toLowerCase()
}

/** Все фразы урока: основные, потом остальные. */
export function allPhrases(practice: LessonPractice): PracticePhrase[] {
  return [...practice.phrases, ...(practice.more ?? [])]
}

/** Имена урока: слова с большой буквы не в начале фразы + известные имена. */
export function properNouns(practice: LessonPractice): Set<string> {
  const out = new Set(KNOWN_PROPER)
  for (const p of allPhrases(practice)) {
    for (const es of [p.es, ...(p.alt ?? [])]) {
      const words = splitWords(es)
      words.slice(1).forEach((w) => {
        const key = stripComma(w)
        if (isUpper(key)) out.add(key)
      })
    }
  }
  return out
}

function stripComma(word: string): string {
  return word.replace(/[,;:]+$/, '')
}

function splitWords(es: string): string[] {
  return es
    .trim()
    .replace(/^[¿¡]/, '')
    .replace(/[.?!…]+$/, '')
    .split(/\s+/)
    .filter(Boolean)
}

export function parseSentence(es: string, proper: ReadonlySet<string>): Sentence {
  const text = es.trim()
  const open = text.startsWith('¿') ? '¿' : text.startsWith('¡') ? '¡' : ''
  const close = text.endsWith('?') ? '?' : text.endsWith('!') ? '!' : '.'
  const words = splitWords(text)
  const keys = words.map((w, i) => {
    const key = stripComma(w)
    return i === 0 && !proper.has(key) ? lowerFirst(key) : key
  })
  return { open, close, words, keys }
}

/** Плитка-ловушка: «Yo» → «yo», имена — как есть. */
export function extraKey(word: string, proper: ReadonlySet<string>): string {
  const key = stripComma(word.trim())
  return proper.has(key) ? key : lowerFirst(key)
}

export type ParsedPhrase = {
  /** Номер в наборе урока (основные — первыми). */
  index: number
  /** Ключ фразы для прогресса и разбора ошибок — сам испанский ответ. */
  key: string
  /** Одна из 100 основных фраз. */
  core: boolean
  phrase: PracticePhrase
  /** Основной ответ и другие верные варианты. */
  answers: Sentence[]
  /** Плитки: слова ответа и ловушки, без повторов-ловушек. */
  tiles: string[]
}

/** Все фразы урока, разобранные на плитки: основные, потом остальные, без повторов. */
export function parsePractice(practice: LessonPractice): ParsedPhrase[] {
  const proper = properNouns(practice)
  const verbs = verbForms(allPhrases(practice).map((p) => parseSentence(p.es, proper)))
  const out: ParsedPhrase[] = []
  const seen = new Set<string>()
  const add = (phrase: PracticePhrase, core: boolean): void => {
    const key = phrase.es.trim()
    if (!key || seen.has(key)) return
    seen.add(key)
    const main = parseSentence(phrase.es, proper)
    const alts = (phrase.alt ?? []).map((a) => parseSentence(a, proper)).filter((a) => !isCaribbean(a, verbs))
    const extra = (phrase.extra ?? []).map((w) => extraKey(w, proper)).filter((w) => w && !main.keys.includes(w))
    out.push({ index: out.length, key, core, phrase, answers: [main, ...alts, ...autoVariants([main, ...alts], verbs)], tiles: [...main.keys, ...new Set(extra)] })
  }
  for (const p of practice.phrases) add(p, true)
  for (const p of practice.more ?? []) add(p, false)
  topUpTiles(out)
  return out
}

/** Меньше плиток не бывает: в короткую фразу добавляются ловушки. */
export const MIN_TILES = 7

/**
 * Эти слова сами не добавляем: с ними может выйти второй верный ответ — «Tú hablas» вместо
 * «Hablas», «No bebo nunca» вместо «Nunca bebo», «la música», «A mí me gusta». Такие ловушки
 * ставятся только в данных урока, где их проверили.
 */
const RISKY = new Set(
  (
    'yo tú él ella usted nosotros nosotras vosotros vosotras ellos ellas ustedes no sí ' +
    'el la los las lo un una unos unas al del me te se nos os le les mí ti conmigo contigo ' +
    'a de en con por para sin sobre hasta desde entre hacia ' +
    'pronto cerca qué quién quiénes cuál cuáles cómo dónde adónde cuándo cuánto cuánta cuántos cuántas porque'
  ).split(' ')
)

function hash(s: string): number {
  let h = 2166136261
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619)
  return h >>> 0
}

/**
 * Короткие фразы (меньше MIN_TILES плиток) добиваем словами, которые в этом уроке чаще всего
 * стоят ловушками во фразах с тем же глаголом, — это его другие формы (hablo → hablamos, hablan).
 * Выбор зависит только от фразы: у неё всегда одни и те же плитки.
 */
function topUpTiles(list: ParsedPhrase[]): void {
  const byVerb = new Map<string, Map<string, number>>()
  const all = new Map<string, number>()
  for (const p of list) {
    const verb = p.phrase.verb ?? ''
    let m = byVerb.get(verb)
    if (!m) byVerb.set(verb, (m = new Map()))
    for (const t of p.tiles.slice(p.answers[0]!.keys.length)) {
      if (RISKY.has(t) || isUpper(t)) continue
      m.set(t, (m.get(t) ?? 0) + 1)
      all.set(t, (all.get(t) ?? 0) + 1)
    }
  }
  for (const p of list) {
    let need = MIN_TILES - p.tiles.length
    if (need <= 0) continue
    const have = new Set([...p.tiles, ...p.answers.flatMap((a) => a.keys)])
    for (const counts of [byVerb.get(p.phrase.verb ?? ''), all]) {
      if (!counts || need <= 0) continue
      const pick = [...counts.entries()]
        .filter(([w]) => !have.has(w))
        .sort((a, b) => b[1] - a[1] || hash(p.key + a[0]) - hash(p.key + b[0]))
        .slice(0, need + 2)
        .sort((a, b) => hash(p.key + '|' + a[0]) - hash(p.key + '|' + b[0]))
        .slice(0, need)
        .map(([w]) => w)
      for (const w of pick) have.add(w)
      p.tiles.push(...pick)
      need -= pick.length
    }
  }
}

/** Подпись 100 основных фраз (прогресс прошлой версии хранился по их номерам). */
export function practiceSignature(practice: LessonPractice): string {
  let h = 0
  for (const p of practice.phrases) {
    for (const ch of p.es + '|' + p.ru) h = (Math.imul(h, 31) + ch.charCodeAt(0)) | 0
  }
  return `${practice.phrases.length}:${(h >>> 0).toString(36)}`
}
