import type { LessonPractice } from './types'

const modules = import.meta.glob('../lessons/*/practice.json', {
  eager: true,
  import: 'default',
}) as Record<string, LessonPractice>

const BY_LESSON = new Map<number, LessonPractice>()
for (const data of Object.values(modules)) BY_LESSON.set(data.lessonNumber, data)

/** Практика урока (practice.json), если она есть. */
export function getLessonPractice(lessonNumber: number): LessonPractice | undefined {
  return BY_LESSON.get(lessonNumber)
}
