/**
 * Практика урока — как упражнения «Полиглота»: по-русски фраза, по-испански собираешь её из слов.
 * Данные — `lessons/lesson-XX/practice.json`: 100 основных фраз (phrases, написаны вручную) и
 * остальные фразы урока (more, их строит tools/practice_gen/lesson_XX.py). За подход — 100 фраз.
 * Проверка: `python tools/check_lessons.py`.
 */

export type PracticePhrase = {
  /** «Вы не работаете?» */
  ru: string
  /** Подсказка, когда по-русски не понять, кто: «вежливо, одному». */
  hint?: string
  /**
   * Ответ: «¿Usted no trabaja?», «Yo como pan.», «¡Abre la puerta!». Знаки ¿…? и ¡…! —
   * только вокруг всей фразы; запятая может стоять после слова.
   */
  es: string
  /** Другие верные варианты из тех же слов (другой порядок, без местоимения). */
  alt?: string[]
  /** Лишние слова-ловушки: ни одно не должно давать верную фразу. */
  extra?: string[]
  /** Кто делает — местоимение из списка лиц (yo, tú, él, ella, usted…): для разбора ошибок. */
  who?: string
  /** Главный глагол фразы, инфинитив: «comer». */
  verb?: string
  /** Темы урока (id из topics), к которым относится фраза. */
  topics?: string[]
}

/** Ветка грамматики урока: по ней считается, где ошибки. section — раздел теории с правилом. */
export type PracticeTopic = { id: string; title: string; section?: string }

export type LessonPractice = {
  lessonNumber: number
  topics: PracticeTopic[]
  /** 100 основных фраз: с них начинается первый подход. */
  phrases: PracticePhrase[]
  /** Остальные фразы урока. */
  more?: PracticePhrase[]
}
