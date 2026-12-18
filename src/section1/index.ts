import settings from './settings.json'
import type { Section1Settings, Section1Topic } from './types'

export type { WordPair, WordGroup, LessonWordsFile } from './lessons'
export { ALL_LESSON_WORDS, getLessonWords } from './lessons'

const cfg: Section1Settings = settings

export function getSection1Panel(): { heading: string; hint: string } {
  return { ...cfg.panel }
}

/** Тема урока («Настоящее время. Глаголы на «-ar»»); если темы нет — «Урок N». */
export function getLessonTitle(n: number): string {
  return cfg.topics.titles?.[n - 1] ?? cfg.topics.titleFormat.replaceAll('{n}', String(n))
}

export function getSection1Topics(): readonly Section1Topic[] {
  return Array.from({ length: cfg.topics.count }, (_, i) => {
    const n = i + 1
    return {
      id: `lesson-${n}`,
      title: getLessonTitle(n),
    }
  })
}
