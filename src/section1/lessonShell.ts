import { THEORY_GOTO_EVENT, createTheoryView } from './theory/theoryView'
import { stopTheoryAudio } from './theory/theoryAudio'
import type { LessonTheory } from './theory/types'
import { createPracticeView } from './practice/practiceView'
import type { LessonPractice } from './practice/types'
import { icon, type IconName } from '../shared/icons'
import { playUiSound } from '../settings/uiSounds'

/**
 * Урок с теорией: сверху «← | Теория | Слова | Практика», ниже — выбранная вкладка.
 * Как меню урока в «Полиглоте» («Описание урока», «Учить новые слова», упражнения).
 * Вкладки создаются при первом открытии и живут, пока открыт урок: вернулся — продолжаешь
 * с того же места. «Практика» — только если у урока есть practice.json.
 */

type Tab = 'theory' | 'words' | 'practice'

const STORAGE_KEY = 'mnemonic-lesson-tab-v1'

/** Карточкам: их спрятали (ушли в другую вкладку или закрыли урок) — выключить микрофон. */
export const LESSON_HIDE_EVENT = 'lesson-hide'

function loadTabs(): Record<string, Tab> {
  try {
    const raw = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}') as unknown
    return raw && typeof raw === 'object' ? (raw as Record<string, Tab>) : {}
  } catch {
    return {}
  }
}

function saveTab(lessonNumber: number, tab: Tab): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ ...loadTabs(), [lessonNumber]: tab }))
  } catch {
    /* ignore */
  }
}

export type LessonShellOptions = {
  lessonNumber: number
  theory: LessonTheory
  /** Загрузка практики урока (practice.json), если она есть. */
  loadPractice?: () => Promise<LessonPractice>
  /** Экран карточек слов урока (createLessonStudyView). */
  createWords: (onPractice?: () => void) => HTMLElement
  onBack: () => void
}

export function createLessonShell(options: LessonShellOptions): HTMLElement {
  const { lessonNumber, theory, loadPractice, createWords, onBack } = options

  const root = document.createElement('div')
  root.className = 'lesson-shell'

  const bar = document.createElement('div')
  bar.className = 'lesson-shell-bar'

  const back = document.createElement('button')
  back.type = 'button'
  back.className = 'lesson-study-back lesson-shell-back'
  back.append(icon('back'))
  back.setAttribute('aria-label', 'Назад')

  const tabs = document.createElement('div')
  tabs.className = 'lesson-shell-tabs'
  tabs.setAttribute('role', 'tablist')
  tabs.setAttribute('aria-label', `Урок ${lessonNumber}`)

  const tabButtons = new Map<Tab, HTMLButtonElement>()
  function tabButton(tab: Tab, iconName: IconName, label: string): void {
    const b = document.createElement('button')
    b.type = 'button'
    b.className = 'lesson-shell-tab'
    b.setAttribute('role', 'tab')
    b.dataset.tab = tab
    b.append(icon(iconName), label)
    b.addEventListener('click', () => show(tab, true))
    tabButtons.set(tab, b)
    tabs.append(b)
  }
  tabButton('theory', 'book', 'Теория')
  tabButton('words', 'cards', 'Слова')
  if (loadPractice) tabButton('practice', 'puzzle', 'Практика')
  tabs.classList.toggle('lesson-shell-tabs--3', tabButtons.size === 3)
  bar.append(back, tabs)

  const body = document.createElement('div')
  body.className = 'lesson-shell-body'
  root.append(bar, body)

  const views = new Map<Tab, HTMLElement>()
  let current: Tab | null = null

  function create(tab: Tab): HTMLElement {
    if (tab === 'words') return createWords(loadPractice ? () => show('practice', true) : undefined)
    if (tab === 'practice' && loadPractice) {
      return createPracticeView({
        lessonNumber,
        load: loadPractice,
        onTheory: (sectionId) => {
          show('theory', true)
          const theoryView = views.get('theory')
          requestAnimationFrame(() => theoryView?.dispatchEvent(new CustomEvent(THEORY_GOTO_EVENT, { detail: sectionId })))
        },
      })
    }
    return createTheoryView({
      theory,
      onWords: () => show('words', true),
      onPractice: loadPractice ? () => show('practice', true) : undefined,
    })
  }

  function hide(tab: Tab): void {
    const view = views.get(tab)
    if (!view) return
    if (tab === 'words') view.dispatchEvent(new Event(LESSON_HIDE_EVENT))
    else stopTheoryAudio()
    view.hidden = true
  }

  function show(tab: Tab, byTap = false): void {
    if (!tabButtons.has(tab)) tab = 'theory'
    if (tab === current) return
    if (current) hide(current)
    current = tab
    saveTab(lessonNumber, tab)
    for (const [key, b] of tabButtons) b.setAttribute('aria-selected', String(key === tab))
    if (byTap) playUiSound('tab')
    let view = views.get(tab)
    if (!view) {
      view = create(tab)
      views.set(tab, view)
      body.append(view)
    }
    view.hidden = false
  }

  back.addEventListener('click', () => {
    stopTheoryAudio()
    if (current) hide(current)
    onBack()
  })

  // Первый раз урок открывается на теории, дальше — на вкладке, где ушёл.
  show(loadTabs()[lessonNumber] ?? 'theory')
  return root
}
