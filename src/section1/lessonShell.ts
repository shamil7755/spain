import { createTheoryView } from './theory/theoryView'
import { stopTheoryAudio } from './theory/theoryAudio'
import type { LessonTheory } from './theory/types'
import { playUiSound } from '../settings/uiSounds'

/**
 * Урок с теорией: сверху «← | 📖 Теория | 🃏 Слова», ниже — выбранная вкладка. Как меню урока
 * в «Полиглоте» («Описание урока», «Учить новые слова»). Карточки слов создаются при первом
 * открытии вкладки и живут, пока открыт урок: вернулся из теории — продолжаешь с того же места.
 */

type Tab = 'theory' | 'words'

const STORAGE_KEY = 'mnemonic-lesson-tab-v1'

/** Карточкам: их спрятали (ушли в теорию или закрыли урок) — выключить микрофон. */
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
  /** Экран карточек слов урока (createLessonStudyView). */
  createWords: () => HTMLElement
  onBack: () => void
}

export function createLessonShell(options: LessonShellOptions): HTMLElement {
  const { lessonNumber, theory, createWords, onBack } = options

  const root = document.createElement('div')
  root.className = 'lesson-shell'

  const bar = document.createElement('div')
  bar.className = 'lesson-shell-bar'

  const back = document.createElement('button')
  back.type = 'button'
  back.className = 'lesson-study-back lesson-shell-back'
  back.textContent = '←'
  back.setAttribute('aria-label', 'Назад')

  const tabs = document.createElement('div')
  tabs.className = 'lesson-shell-tabs'
  tabs.setAttribute('role', 'tablist')
  tabs.setAttribute('aria-label', `Урок ${lessonNumber}`)

  function tabButton(tab: Tab, icon: string, label: string): HTMLButtonElement {
    const b = document.createElement('button')
    b.type = 'button'
    b.className = 'lesson-shell-tab'
    b.setAttribute('role', 'tab')
    b.dataset.tab = tab
    const i = document.createElement('span')
    i.setAttribute('aria-hidden', 'true')
    i.textContent = icon
    b.append(i, label)
    b.addEventListener('click', () => show(tab, true))
    return b
  }
  const theoryTab = tabButton('theory', '📖', 'Теория')
  const wordsTab = tabButton('words', '🃏', 'Слова')
  tabs.append(theoryTab, wordsTab)
  bar.append(back, tabs)

  const body = document.createElement('div')
  body.className = 'lesson-shell-body'
  root.append(bar, body)

  let theoryEl: HTMLElement | null = null
  let wordsEl: HTMLElement | null = null
  let current: Tab | null = null

  function hideWords(): void {
    if (!wordsEl) return
    wordsEl.dispatchEvent(new Event(LESSON_HIDE_EVENT))
    wordsEl.hidden = true
  }

  function show(tab: Tab, byTap = false): void {
    if (tab === current) return
    current = tab
    saveTab(lessonNumber, tab)
    theoryTab.setAttribute('aria-selected', String(tab === 'theory'))
    wordsTab.setAttribute('aria-selected', String(tab === 'words'))
    if (byTap) playUiSound('tab')
    if (tab === 'theory') {
      hideWords()
      if (!theoryEl) {
        theoryEl = createTheoryView({ theory, onWords: () => show('words', true) })
        body.append(theoryEl)
      }
      theoryEl.hidden = false
    } else {
      stopTheoryAudio()
      if (theoryEl) theoryEl.hidden = true
      if (!wordsEl) {
        wordsEl = createWords()
        body.append(wordsEl)
      }
      wordsEl.hidden = false
    }
  }

  back.addEventListener('click', () => {
    stopTheoryAudio()
    hideWords()
    onBack()
  })

  // Первый раз урок открывается на теории, дальше — на вкладке, где ушёл.
  show(loadTabs()[lessonNumber] ?? 'theory')
  return root
}
