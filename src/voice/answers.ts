/**
 * Какие ответы голосом засчитывать для карточки.
 *
 * Из текста карточки («¡Encantado/a!», «называть, звать, звонить», «tener frío (tengo frío)»)
 * получаем список фраз, которые человек может сказать вслух. Эти же фразы идут в «словарь»
 * распознавателя: он выбирает только из них — так он точнее и быстрее.
 */
import type { VoiceLang } from './engine'

/** Сравнение без регистра, ударений, «ё» и знаков препинания. */
export function normVoice(text: string): string {
  return String(text || '')
    .toLowerCase()
    .replace(/ё/g, 'е')
    .normalize('NFD')
    .replace(/\p{M}+/gu, '')
    .replace(/[^\p{L}\p{N}\s]/gu, ' ')
    .replace(/\s+/g, ' ')
    .trim()
}

/** Фраза в виде для распознавателя: строчные буквы с ударениями, без знаков препинания. */
function cleanPhrase(text: string): string {
  return fixMixedScript(
    text
      .normalize('NFC')
      .toLowerCase()
      .replace(/[^\p{L}\p{N}\s]/gu, ' ')
      .replace(/\s+/g, ' ')
      .trim()
  )
}

/** В русском слове попадаются латинские двойники букв («cдать» с латинской c) — меняем на кириллицу. */
const LATIN_TO_CYRILLIC: Record<string, string> = { a: 'а', c: 'с', e: 'е', o: 'о', p: 'р', x: 'х', y: 'у', k: 'к', m: 'м' }
function fixMixedScript(phrase: string): string {
  return phrase
    .split(' ')
    .map((w) => (/[а-яё]/.test(w) && /[a-z]/.test(w) ? w.replace(/[a-z]/g, (ch) => LATIN_TO_CYRILLIC[ch] ?? ch) : w))
    .join(' ')
}

/**
 * Связки, которые остаются хвостом после разбиения по запятой («думать, что…» → «что») и сами
 * ответом не считаются. Но если вся карточка и есть это слово («что?», «как?», «¿qué?») — это ответ.
 */
const NOT_AN_ANSWER = new Set(['что', 'как', 'чтобы', 'que', 'de'])

/** Женская форма из записи «encantado/a», «profesor/a», «восхищён/на», «очарован/на». */
function feminine(base: string, suffix: string, lang: VoiceLang): string {
  if (lang === 'es') return base.endsWith('o') ? base.slice(0, -1) + suffix : base + suffix
  if (base.endsWith('ён')) return base.slice(0, -2) + 'ена'
  if (base.endsWith('н') && suffix === 'на') return base + 'а'
  return base + suffix
}

/** Все фразы, которые засчитываются как правильный ответ на карточку. */
export function answerVariants(text: string, lang: VoiceLang): string[] {
  const out = new Set<string>()

  const whole = cleanPhrase(text.replace(/\([^)]*\)/g, ' '))
  const add = (raw: string): void => {
    const phrase = cleanPhrase(raw)
    if (!phrase || (NOT_AN_ANSWER.has(phrase) && phrase !== whole)) return
    out.add(phrase)
    // Артикль не обязателен: «la casa» и просто «casa» — оба правильно.
    const noArticle = lang === 'es' ? /^(el|la|los|las)\s+(.+)$/.exec(phrase) : null
    if (noArticle) out.add(noArticle[2]!)
  }

  const addForms = (raw: string): void => {
    const slash = /(\p{L}+)\/(\p{L}{1,3})(?!\p{L})/u.exec(raw)
    if (!slash) return add(raw)
    const [whole, base, suffix] = slash
    add(raw.replace(whole, base!))
    add(raw.replace(whole, feminine(base!, suffix!, lang)))
  }

  // В скобках — либо другая форма того же ответа («tengo frío», «мне холодно»), либо пояснение
  // («вежливо»). Пояснение вслух никто не скажет, поэтому засчитываем и то и другое.
  const inner: string[] = []
  const main = text.replace(/\(([^)]*)\)/g, (_m, inside: string) => {
    inner.push(inside)
    return ' '
  })
  addForms(main)
  for (const chunk of [main, ...inner]) {
    for (const part of chunk.split(/[,;!?¡¿…]|\s\/\s/)) addForms(part)
  }
  return [...out]
}

/** Есть ли в услышанном одна из фраз (целыми словами). */
export function heardOneOf(heard: string, phrases: readonly string[]): boolean {
  const hay = ' ' + normVoice(heard) + ' '
  return phrases.some((p) => {
    const n = normVoice(p)
    return n !== '' && hay.includes(' ' + n + ' ')
  })
}
