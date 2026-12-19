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

export type LetterRow = { letter: string; sound: Rich; when?: Rich; example: Example }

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
  | { type: 'summary'; rows: { label: string; text: Rich }[] }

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
