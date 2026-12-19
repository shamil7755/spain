/*
 * Лица для «Попробуй сам»: испанское местоимение, как сказать по-русски и какая форма глагола.
 * Без импортов во время выполнения — файл читают и скрипты проверки.
 */

export type Person = {
  es: string
  /** «я», «Вы»… — с маленькой буквы, кроме вежливого «Вы». */
  ru: string
  /** Номер испанской формы: 0 yo, 1 tú, 2 él, 3 nosotros, 4 vosotros, 5 ellos. */
  form: number
  /** Номер русской формы: 0 я, 1 ты, 2 он, 3 мы, 4 вы, 5 они. */
  ruForm: number
  /** Женский род: для «говорил|говорила» берётся вторая форма. */
  fem?: boolean
  /** Пояснение после ответа (разметка теории). */
  note?: string
}

export const PERSONS: Record<string, Person> = {
  yo: { es: 'yo', ru: 'я', form: 0, ruForm: 0 },
  tú: { es: 'tú', ru: 'ты', form: 1, ruForm: 1 },
  él: { es: 'él', ru: 'он', form: 2, ruForm: 2 },
  ella: { es: 'ella', ru: 'она', form: 2, ruForm: 2, fem: true },
  usted: { es: 'usted', ru: 'Вы', form: 2, ruForm: 4, note: 'С **usted** — как с **él**.' },
  nosotros: { es: 'nosotros', ru: 'мы', form: 3, ruForm: 3 },
  nosotras: { es: 'nosotras', ru: 'мы', form: 3, ruForm: 3, fem: true },
  vosotros: { es: 'vosotros', ru: 'вы', form: 4, ruForm: 4 },
  vosotras: { es: 'vosotras', ru: 'вы', form: 4, ruForm: 4, fem: true },
  ellos: { es: 'ellos', ru: 'они', form: 5, ruForm: 5 },
  ellas: { es: 'ellas', ru: 'они', form: 5, ruForm: 5, fem: true },
  ustedes: { es: 'ustedes', ru: 'Вы', form: 5, ruForm: 4, note: 'С **ustedes** — как с **ellos**.' },
}

/** С какими формами путают форму лица: yo -o ↔ -a, -as; nosotros -amos ↔ -an, -áis… */
const CONFUSED: Record<number, number[]> = {
  0: [2, 1, 3],
  1: [2, 4, 0],
  2: [1, 5, 0],
  3: [5, 4, 2],
  4: [1, 3, 5],
  5: [2, 4, 3],
}

/** Вежливое «Вы»: путают с формой «вы» (vosotros) и с «ты». */
const CONFUSED_POLITE: Record<string, number[]> = {
  usted: [1, 4, 5],
  ustedes: [4, 2, 1],
}

/**
 * Два неверных варианта к форме лица: из items (окончания или формы по лицам) — сначала те,
 * с которыми путают чаще, потом любые другие; пустые и совпадающие с ответом пропускаются.
 */
export function confusedOptions(items: readonly string[], person: Person, count = 2): string[] {
  const right = items[person.form] ?? ''
  const order = [...(CONFUSED_POLITE[person.es] ?? CONFUSED[person.form] ?? []), 0, 1, 2, 3, 4, 5]
  const out: string[] = []
  for (const i of order) {
    const item = items[i] ?? ''
    if (!item || item === right || out.includes(item)) continue
    out.push(item)
    if (out.length >= count) break
  }
  return out
}

/** Русская форма для лица: «говорил|говорила» → женская для ella, nosotras… */
export function ruFormFor(ruForms: readonly string[], person: Person): string {
  const raw = ruForms[person.ruForm] ?? ''
  const [masc, fem] = raw.split('|')
  return (person.fem && fem ? fem : masc) ?? ''
}

/** Основа, если все формы лиц = основа + окончание; иначе null. */
export function commonStem(forms: readonly string[], endings: readonly string[], persons: readonly Person[]): string | null {
  let stem: string | null = null
  for (const p of persons) {
    const form = forms[p.form] ?? ''
    const end = endings[p.form] ?? ''
    if (!form || !form.endsWith(end)) return null
    const s = form.slice(0, form.length - end.length)
    if (stem === null) stem = s
    else if (stem !== s) return null
  }
  return stem
}

export function capitalize(text: string): string {
  return text ? text[0]!.toUpperCase() + text.slice(1) : text
}

/** Шаблон «{Who} {form}.» → «Él habla.» */
export function fillTemplate(template: string, values: Record<string, string>): string {
  return template.replace(/\{(\w+)\}/g, (m, key: string) => values[key] ?? m)
}
