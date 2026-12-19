/**
 * Теория урока — как «Описание урока» в «Полиглоте»: файл `lessons/lesson-XX/theory.json`.
 *
 * Текст с разметкой (тип Rich): **жирный**, ==выделение== (окончания, особые буквы),
 * __ударная буква__. Всё остальное — обычный текст, HTML не разбирается.
 *
 * say — что звучит по нажатию: файл ищется сначала в src/assets/theory-audio/lesson-XX/,
 * потом среди слов уроков (src/assets/audio/). false — без звука. Озвучка — Clara в ElevenLabs:
 * `python tools/eleven_words.py texts --theory 1`, потом `install … --theory 1`.
 */
export type Rich = string

/** Испанский пример: es — что видно (с разметкой), say — что звучит (по умолчанию es без разметки). */
export type Example = { es: Rich; ru?: Rich; say?: string | false }

/** Строка таблицы чтения: буква, как звучит, когда, и 2–3 слова-примера. */
export type LetterRow = { letter: string; sound: Rich; when?: Rich; examples: Example[] }

export type PairRow = { es: string; ru: Rich; say?: string | false }

export type ConjRow = { who: string; end: string; ru: Rich; say?: string | false }

/** Плитка в схеме фразы: кто, частица no, глагол, знак. */
export type Tile = { t: string; role?: 'who' | 'neg' | 'verb' | 'mark' }

export type CheckItem =
  /** Вопрос с вариантами ответа. */
  | { kind: 'choice'; q: Rich; options: string[]; answer: number; explain?: Rich; say?: string }
  /** Слово по слогам через «·»: нажать на ударный. */
  | { kind: 'stress'; word: string; answer: number; ru?: string; explain?: Rich; say?: string }
  /** Основа глагола и выбор окончания. */
  | { kind: 'ending'; who: string; stem: string; options: string[]; answer: number; ru?: Rich; explain?: Rich; say?: string }
  /** Собрать фразу из плиток; extra — лишние плитки, question — фраза в ¿…?. */
  | { kind: 'build'; ru: string; answer: string[]; extra?: string[]; question?: boolean; say?: string }

/**
 * Карточка шпаргалки.
 * sounds — звук и какие буквы его дают; stress — правило ударения со схемой слогов
 * (penult — предпоследний, last — последний, mark — где знак); table — таблица
 * «кто + форма» по столбцам; formulas — схемы фраз из плиток с переводом.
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

export type TheoryBlock =
  | { type: 'p'; text: Rich }
  | { type: 'rule'; text: Rich; examples?: Example[] }
  | { type: 'note'; title?: string; items: Rich[] }
  | { type: 'examples'; items: Example[] }
  | { type: 'letters'; rows: LetterRow[] }
  | { type: 'pairs'; rows: PairRow[] }
  | { type: 'conj'; verb: string; ru: string; stem: string; rows: ConjRow[] }
  | { type: 'endings'; items: string[] }
  | { type: 'pattern'; mark: string; title: string; text: Rich; tiles: Tile[]; examples: Example[] }
  | { type: 'check'; title?: string; items: CheckItem[] }
  /**
   * «Попробуй сам» с выбором глагола: для выбранного глагола — окончание по каждому лицу.
   * verbs — инфинитивы из practice.json урока (там же русские формы), persons — лица оттуда же;
   * «él|ella» — одно из двух, наугад.
   */
  | { type: 'drill'; title?: string; verbs: string[]; persons: string[] }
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
