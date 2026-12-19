/**
 * Практика урока — как упражнения «Полиглота»: по-русски фраза, по-испански собираешь её из слов.
 * Данные — `lessons/lesson-XX/practice.json`: окончания, лица и глаголы урока с русскими формами.
 * Фразы из них строит generate.ts (все сочетания «кто + (no) + глагол», утверждение, отрицание, вопрос).
 */

/** Лицо: испанское местоимение и как его сказать по-русски. */
export type PracticePerson = {
  es: string
  /** «я», «Вы»… — с маленькой буквы, кроме вежливого «Вы». */
  ru: string
  /** Номер окончания в endings: 0 yo … 5 ellos. */
  end: number
  /** Номер русской формы глагола: 0 я, 1 ты, 2 он, 3 мы, 4 вы, 5 они. */
  form: number
  /** Подсказка, когда по-русски не понять, кто: «вежливо, одному». */
  hint?: string
  /** Без вопросов: «Я работаю?» по-русски не говорят. */
  noQuestion?: boolean
  /** Как часто попадается (по умолчанию 1): «только женщины» и «вы» друзьям — реже. */
  weight?: number
  /** Пояснение после ответа в «Попробуй сам» (разметка теории): «С **usted** — как с **él**.» */
  note?: string
}

export type PracticeVerb = {
  es: string
  /** Русский инфинитив: «говорить». */
  inf: string
  /** Русские формы: я, ты, он, мы, вы, они. */
  ru: string[]
}

export type LessonPractice = {
  lessonNumber: number
  /** Окончания по лицам: yo, tú, él, nosotros, vosotros, ellos. */
  endings: string[]
  persons: PracticePerson[]
  verbs: PracticeVerb[]
}

export type PhraseKind = 'yes' | 'no' | 'q'

export type Phrase = {
  /** «hablar/usted/q» — стабильный ключ фразы. */
  id: string
  kind: PhraseKind
  verb: string
  person: string
  /** Вес лица: чем меньше, тем реже фраза попадается. */
  weight: number
  /** «Вы не работаете?» */
  ru: string
  hint?: string
  /** Слова ответа по порядку, без знаков: ["Usted", "no", "trabaja"]. */
  words: string[]
  /** Фраза целиком: «¿Usted no trabaja?». */
  es: string
}
