import type { LessonPractice } from './types'

/*
 * Фразы практики грузятся, только когда урок открыт: в уроке их сотни и тысячи, и всем урокам
 * сразу место в начальной загрузке приложения не нужно.
 */
const loaders = import.meta.glob<LessonPractice>('../lessons/*/practice.json', { import: 'default' })

const BY_LESSON = new Map<number, () => Promise<LessonPractice>>()
for (const [path, load] of Object.entries(loaders)) {
  const m = /lesson-(\d+)\/practice\.json$/.exec(path)
  if (m) BY_LESSON.set(Number(m[1]), load)
}

const cache = new Map<number, Promise<LessonPractice>>()

/** Загрузка практики урока (practice.json), если она есть. */
export function lessonPracticeLoader(lessonNumber: number): (() => Promise<LessonPractice>) | undefined {
  const load = BY_LESSON.get(lessonNumber)
  if (!load) return undefined
  return () => {
    let p = cache.get(lessonNumber)
    if (!p) {
      p = load()
      cache.set(lessonNumber, p)
      p.catch(() => cache.delete(lessonNumber))
    }
    return p
  }
}
