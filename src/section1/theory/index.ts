import type { LessonTheory } from './types'

const files = import.meta.glob('../lessons/*/theory.json', { eager: true, import: 'default' }) as Record<
  string,
  LessonTheory
>

const BY_LESSON = new Map<number, LessonTheory>()
for (const theory of Object.values(files)) BY_LESSON.set(theory.lessonNumber, theory)

/** Теория урока, если она уже написана (`lessons/lesson-XX/theory.json`). */
export function getLessonTheory(lessonNumber: number): LessonTheory | undefined {
  return BY_LESSON.get(lessonNumber)
}

export type { LessonTheory } from './types'
