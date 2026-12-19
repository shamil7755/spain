/**
 * Теория урока — как «Описание урока» в «Полиглоте»: файл `lessons/lesson-XX/theory.json`.
 *
 * Текст с разметкой (тип Rich): **жирный**, ==выделение== (окончания, особые буквы),
 * __ударная буква__. Всё остальное — обычный текст, HTML не разбирается.
 *
 * say — что звучит по нажатию: файл ищется сначала в src/assets/theory-audio/lesson-XX/,
 * потом среди слов уроков (src/assets/audio/). false — без звука. Озвучка — Clara в ElevenLabs:
 * `python tools/eleven_words.py texts --theory 1`, потом `install … --theory 1`.
 * Проверка всех уроков: `python tools/check_lessons.py`.
 */
export type Rich = string

/** Испанский пример: es — что видно (с разметкой), say — что звучит (по умолчанию es без разметки). */
export type Example = { es: Rich; ru?: Rich; say?: string | false }

/** Строка таблицы чтения: буква, как звучит, когда, и 2–3 слова-примера. */
export type LetterRow = { letter: string; sound: Rich; when?: Rich; examples: Example[] }

export type PairRow = { es: string; ru: Rich; say?: string | false }

/**
 * Строка спряжения. У правильного глагола — end: окончание к основе блока (stem + ==end==).
 * У неправильного — form: форма целиком с разметкой («==tengo==», «t==ie==nes»).
 */
export type ConjRow = { who: string; end?: string; form?: Rich; ru: Rich; say?: string | false }

/**
 * Плитка в схеме фразы. role — цвет и подпись под плиткой: who «кто», neg «не», verb «делает»,
 * q «вопрос», obj «что / кого / где», mark — знак без плитки. cap — своя подпись вместо обычной.
 */
export type Tile = { t: string; role?: 'who' | 'neg' | 'verb' | 'q' | 'obj' | 'mark'; cap?: string }

export type CheckItem =
  /** Вопрос с вариантами ответа. */
  | { kind: 'choice'; q: Rich; options: string[]; answer: number; explain?: Rich; say?: string }
  /** Слово по слогам через «·»: нажать на ударный. */
  | { kind: 'stress'; word: string; answer: number; ru?: string; explain?: Rich; say?: string }
  /** Основа глагола и выбор окончания. */
  | { kind: 'ending'; who: string; stem: string; options: string[]; answer: number; ru?: Rich; explain?: Rich; say?: string }
  /**
   * Пропуск во фразе: before [___] after, варианты — испанские слова или формы.
   * «Yo ___ en casa.» → estoy / soy / está.
   */
  | { kind: 'gap'; before?: string; after?: string; options: string[]; answer: number; ru?: Rich; explain?: Rich; say?: string }
  /**
   * Собрать фразу из плиток; extra — лишние плитки. question — фраза в ¿…?, exclaim — в ¡…!,
   * иначе с точкой.
   */
  | { kind: 'build'; ru: string; answer: string[]; extra?: string[]; question?: boolean; exclaim?: boolean; say?: string }

/**
 * Карточка шпаргалки.
 * sounds — звук и какие буквы его дают; stress — правило ударения со схемой слогов
 * (penult — предпоследний, last — последний, mark — где знак); table — таблица
 * «кто + форма» по столбцам (1–3 столбца); formulas — схемы фраз из плиток с переводом;
 * pairs — список «испанское — русское» (слова, обороты).
 */
export type SheetCard =
  | {
      kind: 'sounds'
      icon: string
      title: string
      items: { sound: string; letters: string[]; examples: Rich[] }[]
      note?: Rich
    }
  | {
      kind: 'stress'
      icon: string
      title: string
      rows: { ends: string[]; at: 'penult' | 'last' | 'mark'; text: Rich; examples: Rich[] }[]
      note?: Rich
    }
  | {
      kind: 'table'
      icon: string
      title: string
      cols: string[]
      rows: { who: string; ru: string; form: Rich }[][]
      note?: Rich
    }
  | {
      kind: 'formulas'
      icon: string
      title: string
      rows: { mark: string; tiles: Tile[]; ru: string }[]
      note?: Rich
    }
  | {
      kind: 'pairs'
      icon: string
      title: string
      rows: { es: Rich; ru: Rich }[]
      note?: Rich
    }

/**
 * Глагол для «Попробуй сам». forms — испанские формы по лицам: yo, tú, él/ella/usted,
 * nosotros, vosotros, ellos/ustedes (неиспользуемое лицо — ""). ruForms — русские формы:
 * я, ты, он, мы, вы, они; «говорил|говорила» — мужская|женская (для ella, nosotras…).
 */
export type DrillVerb = { es: string; ru: string; forms: string[]; ruForms: string[] }

export type TheoryBlock =
  | { type: 'p'; text: Rich }
  | { type: 'rule'; text: Rich; examples?: Example[] }
  | { type: 'note'; title?: string; items: Rich[] }
  | { type: 'examples'; items: Example[] }
  | { type: 'letters'; rows: LetterRow[] }
  | { type: 'pairs'; rows: PairRow[] }
  /**
   * Спряжение. stem — основа правильного глагола (строки с end); без stem строки дают form.
   * sub — своя строка под глаголом вместо «основа X- + окончание».
   */
  | { type: 'conj'; verb: string; ru: string; stem?: string; sub?: Rich; rows: ConjRow[] }
  | { type: 'endings'; items: string[] }
  | { type: 'pattern'; mark: string; title: string; text: Rich; tiles: Tile[]; examples: Example[] }
  | { type: 'check'; title?: string; items: CheckItem[] }
  /**
   * «Попробуй сам» с выбором глагола: для выбранного глагола — форма по каждому лицу.
   * persons — местоимения: yo, tú, él, ella, usted, nosotros, nosotras, vosotros, vosotras,
   * ellos, ellas, ustedes; «él|ella» — одно из двух наугад.
   * endings — окончания по лицам (6 штук): если все формы глагола = основа + окончание,
   * выбирают окончание (как в уроке 1), иначе — форму целиком из трёх.
   * say — что звучит после ответа: шаблон с {Who} {who} {form} {Form}, по умолчанию «{Who} {form}.».
   * ruLine — русская строка: шаблон с {who} {ru}, по умолчанию «{who} {ru}».
   * lead — что стоит перед пропуском: шаблон с {who} {Who}, по умолчанию «{who}» («tú: no» для «Не делай!»).
   * sub — своя строка под глаголом вместо «основа X- + окончание».
   */
  | {
      type: 'drill'
      title?: string
      persons: string[]
      verbs: DrillVerb[]
      endings?: string[]
      say?: string
      ruLine?: string
      lead?: string
      sub?: Rich
    }
  | { type: 'summary'; rows: { label: string; text: Rich }[] }
  | { type: 'sheet'; cards: SheetCard[] }

export type TheorySection = {
  id: string
  icon: string
  /** Подпись в строке разделов сверху. */
  short: string
  title: string
  blocks: TheoryBlock[]
}

export type LessonTheory = {
  lessonNumber: number
  title: string
  intro: Rich
  sections: TheorySection[]
}
