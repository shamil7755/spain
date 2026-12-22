import { getSection1Topics } from './index'
import { lessonNumberFromId } from '../shared/wordKey'
import { lessonGrade } from './practice/stats'

export type Section1ListOptions = {
  onLessonSelect: (lessonNumber: number) => void
  getLessonProgress?: (lessonNumber: number) => { mastered: number; total: number }
  /** Сколько раз урок пройден целиком. */
  getLessonPasses?: (lessonNumber: number) => number
}

function span(className: string, text = ''): HTMLSpanElement {
  const s = document.createElement('span')
  s.className = className
  s.textContent = text
  return s
}

/** «(пройден 5 раз)», «(пройден 2 раза)»; ни разу — ничего. */
function passesText(passes: number): string {
  if (passes < 1) return ''
  const mod10 = passes % 10
  const mod100 = passes % 100
  const word = mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14) ? 'раза' : 'раз'
  return ` (пройден ${passes} ${word})`
}

function statusText(mastered: number, total: number): string {
  if (total === 0) return 'скоро'
  if (mastered >= total) return `пройден · ${total} слов`
  if (mastered === 0) return `${total} слов · ещё не начат`
  return `${mastered} из ${total} освоено`
}

/** Список карточек тем (раздел 1): номер, название, подпись и полоска прогресса. */
export function createSection1TopicList(options: Section1ListOptions): HTMLElement {
  const { onLessonSelect, getLessonProgress, getLessonPasses } = options
  const list = document.createElement('div')
  list.className = 'section1-list'

  for (const topic of getSection1Topics()) {
    const lessonNum = lessonNumberFromId(topic.id)
    const progress = lessonNum > 0 ? (getLessonProgress?.(lessonNum) ?? { mastered: 0, total: 0 }) : { mastered: 0, total: 0 }
    const isEmpty = progress.total === 0
    const isDone = !isEmpty && progress.mastered >= progress.total

    const card = document.createElement('button')
    card.type = 'button'
    card.className = 'section1-card'
    card.dataset.lesson = String(lessonNum)
    if (isDone) card.classList.add('section1-card--done')

    const num = span('section1-card-num', lessonNum > 0 ? String(lessonNum) : '•')
    const body = span('section1-card-body')
    const title = span('section1-card-title', topic.title)
    const passes = lessonNum > 0 && !isEmpty ? (getLessonPasses?.(lessonNum) ?? 0) : 0
    const status = span('section1-card-status', statusText(progress.mastered, progress.total) + passesText(passes))
    const bar = span('section1-card-bar')
    const fill = document.createElement('i')
    fill.style.width = isEmpty ? '0' : `${Math.round((progress.mastered / progress.total) * 100)}%`
    bar.append(fill)
    body.append(title, status, bar)
    card.append(num, body)
    const mark = lessonNum > 0 ? lessonGrade(lessonNum) : null
    const grade = mark?.grade ?? null
    if (mark) {
      // Пока в практике ни одного ответа — серая 0,0; дальше цвет по оценке.
      const tone = !mark.answered ? 'none' : mark.grade > 4.5 ? 'good' : mark.grade >= 3 ? 'mid' : 'bad'
      const g = span(`section1-card-grade section1-card-grade--${tone}`, mark.grade.toFixed(1).replace('.', ','))
      g.title = mark.answered ? 'Оценка по последним 100 фразам практики' : 'Практика ещё не начата'
      card.append(g)
    }
    card.setAttribute('aria-label', `Урок ${lessonNum}. ${topic.title}: ${status.textContent}` + (grade !== null ? `. Оценка ${grade}` : ''))

    if (isEmpty) {
      // Урок ещё не наполнен словами — не даём открыть пустой экран изучения.
      card.classList.add('section1-card--empty')
      card.disabled = true
      card.setAttribute('aria-disabled', 'true')
    } else {
      card.addEventListener('click', () => onLessonSelect(lessonNum))
    }
    list.appendChild(card)
  }

  return list
}
