import { TAB_IDS, createTabStore, type TabId } from './nav'
import { panelHint, panelTitle } from './content'
import { addToHomeScreen, checkHomeScreen } from './auth/telegramUi'
import { createSection1TopicList } from './section1/render'
import { createSection3Categories } from './section3/render'
import { createSetsPanel } from './section2/render'
import { createSettingsPanel } from './settings/render'
import { playUiSound } from './settings/uiSounds'
import { pulse } from './settings/motion'
import { getLessonWords } from './section1'
import { flattenLessonWords } from './section1/flattenLessonWords'
import { createLessonStudyView, type StudyCard } from './section1/lessonStudyView'
import { createLessonShell } from './section1/lessonShell'
import { getLessonTheory } from './section1/theory'
import { lessonPracticeLoader } from './section1/practice'
import { plural, wordsCount } from './shared/plural'
import { icon } from './shared/icons'
import { getLessonPasses, recordLessonPass } from './section1/lessonPasses'
import {
  getDueWords,
  getLessonMasteredCount,
  isWordFamiliar,
  isWordMastered,
  markWordSeen,
  recordWordAttempt,
  resetLessonProgress,
  setWordToLearn,
  type WordCategoryItem,
} from './section3/progress'

/** Сколько слов повторяем за один раз: больше — утомительно, остальные подождут. */
const REVIEW_PORTION = 30

/** Ответ на карточку. «Учить» (кнопкой или голосом) — слово ещё и в список «Учить» в «Наборах». */
function answerWord(lessonNumber: number, es: string, action: 'learn' | 'know') {
  const state = recordWordAttempt(lessonNumber, es, action)
  if (action === 'learn') setWordToLearn(lessonNumber, es, true)
  return state
}

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props?: Partial<HTMLElementTagNameMap[K]> & { className?: string },
  children?: (Node | string)[]
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (props) {
    Object.assign(node, props)
    if ('className' in props && props.className) {
      node.className = props.className
    }
  }
  if (children) {
    for (const c of children) {
      node.append(typeof c === 'string' ? document.createTextNode(c) : c)
    }
  }
  return node
}

/** Иконки (контур, currentColor) и подписи нижнего меню. */
const TAB_META: Record<TabId, { label: string; icon: string }> = {
  '1': {
    label: 'Уроки',
    icon: '<rect x="3" y="4" width="13" height="16" rx="2.5"/><path d="M19 7v12a2 2 0 0 1-2 2H8"/><path d="M7 9h5M7 13h5"/>',
  },
  '2': {
    label: 'Наборы',
    icon: '<path d="M12 3l8 4.5-8 4.5-8-4.5z"/><path d="M4 12l8 4.5 8-4.5"/><path d="M4 16.5L12 21l8-4.5"/>',
  },
  '3': {
    label: 'Словарь',
    icon: '<path d="M4 5a2 2 0 0 1 2-2h13v15H6a2 2 0 0 0-2 2z"/><path d="M4 20a2 2 0 0 0 2 2h13v-4"/><path d="M9 8h6"/>',
  },
  '4': {
    label: 'Настройки',
    icon: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
  },
}

export type MountOptions = {
  /** Имя пользователя для шапки — пусто в офлайн-сборке, где входа нет. */
  userName?: string
}

export function mountApp(root: HTMLElement, options: MountOptions = {}): void {
  const store = createTabStore('1')

  const heading = el('h1')
  const hint = el('p')

  // Шапка: слева заголовок раздела, справа — под кем вошли.
  const userBadge = el('span', { className: 'app-user-badge' })
  userBadge.textContent = options.userName ?? ''
  userBadge.hidden = !options.userName

  // Ярлык на главный экран: кнопку показываем, только если клиент это умеет и ярлыка ещё нет.
  const homeBtn = el('button', { type: 'button', className: 'app-home-btn' })
  homeBtn.textContent = 'На главный экран'
  homeBtn.hidden = true

  let canAddToHome = false
  function syncHomeBtn(): void {
    homeBtn.hidden = !canAddToHome || store.get() !== '1'
  }

  homeBtn.addEventListener('click', () => {
    addToHomeScreen()
    canAddToHome = false
    syncHomeBtn()
  })
  checkHomeScreen((canAdd) => {
    canAddToHome = canAdd
    syncHomeBtn()
  })

  const headingRow = el('div', { className: 'app-panel-heading-row' }, [heading, userBadge])
  const body = el('div', { className: 'app-panel-body' })
  const defaultBody = el('div', { className: 'app-card' }, [
    'Карточки появятся здесь',
  ])

  const panel = el('section', { className: 'app-panel' })
  panel.id = 'panel-main'
  panel.setAttribute('role', 'tabpanel')
  panel.setAttribute('aria-labelledby', 'tab-1')
  panel.append(headingRow, hint, homeBtn, body)

  const main = el('main', { className: 'app-main' }, [panel])

  const lessonOverlay = el('div', { className: 'app-lesson-overlay' })
  lessonOverlay.setAttribute('aria-hidden', 'true')

  const tabElements = new Map<TabId, HTMLButtonElement>()

  const nav = el('nav', { className: 'app-bottom-nav' })
  nav.setAttribute('role', 'tablist')
  nav.setAttribute('aria-label', 'Основные разделы')

  for (const id of TAB_IDS) {
    const btn = el('button', { type: 'button' })
    btn.id = `tab-${id}`
    btn.setAttribute('role', 'tab')
    btn.setAttribute('aria-controls', 'panel-main')
    btn.setAttribute('aria-selected', String(id === store.get()))
    btn.tabIndex = id === store.get() ? 0 : -1
    const meta = TAB_META[id]
    btn.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${meta.icon}</svg><span>${meta.label}</span>`
    btn.addEventListener('click', () => {
      if (store.get() !== id) playUiSound('tab')
      store.set(id)
    })
    tabElements.set(id, btn)
    nav.appendChild(btn)
  }

  // Куда вернуть фокус после закрытия урока (карточка урока, которую нажали).
  let elementToRefocusOnClose: HTMLElement | null = null

  function onLessonKeydown(e: KeyboardEvent): void {
    if (e.key === 'Escape') {
      e.preventDefault()
      closeLesson()
    }
  }

  /** Общий показ полноэкранного оверлея карточки — и для урока (раздел 1), и для ревью (раздел 3). */
  function showStudyOverlay(view: HTMLElement): void {
    // «Ещё раз» открывает экран поверх того же экрана — тогда место возврата уже запомнено.
    if (!lessonOverlay.classList.contains('is-open')) {
      elementToRefocusOnClose = document.activeElement instanceof HTMLElement ? document.activeElement : null
    }
    lessonOverlay.replaceChildren(view)
    lessonOverlay.classList.add('is-open')
    lessonOverlay.setAttribute('aria-hidden', 'false')
    main.classList.add('is-hidden')
    nav.classList.add('is-hidden')
    document.documentElement.classList.add('lesson-open')
    document.addEventListener('keydown', onLessonKeydown)
    // Без клавиатурного доступа урок можно было закрыть только свайпом/кликом мыши.
    const backBtn = view.querySelector<HTMLElement>('.lesson-study-back')
    ;(backBtn ?? view).focus()
  }

  function openLesson(lessonNumber: number): void {
    const createWords = (onPractice?: () => void): HTMLElement => {
      const file = getLessonWords(lessonNumber)
      const totals = getLessonMasteredCount(lessonNumber)
      const words: StudyCard[] = file
        ? flattenLessonWords(file)
            .filter((w) => !isWordMastered(lessonNumber, w.es))
            .map((w) => ({ ...w, lessonNumber }))
        : []
      return createLessonStudyView({
        words,
        totalWords: totals.total,
        masteredStartCount: totals.mastered,
        getRestart: () => ({
          label: 'Пройти ещё раз',
          confirm: 'Точно? Слова урока начнутся с нуля',
          run: () => {
            resetLessonProgress(lessonNumber)
            openLesson(lessonNumber)
          },
        }),
        onPractice,
        isFamiliar: isWordFamiliar,
        onWordSeen: (ln, es) => markWordSeen(ln, es),
        onWordAction: answerWord,
        onComplete: () => recordLessonPass(lessonNumber),
        onBack: closeLesson,
      })
    }
    // У урока есть теория — вкладки «Теория | Слова | Практика» (src/section1/lessonShell.ts).
    const theory = getLessonTheory(lessonNumber)
    const loadPractice = lessonPracticeLoader(lessonNumber)
    showStudyOverlay(
      theory ? createLessonShell({ lessonNumber, theory, loadPractice, createWords, onBack: closeLesson }) : createWords()
    )
  }

  function toStudyCards(items: WordCategoryItem[]): StudyCard[] {
    return items.map((item) => ({
      es: item.es,
      ru: item.ru,
      hint: item.hint,
      asset: item.asset,
      lessonNumber: item.lessonNumber,
    }))
  }

  /** Карточка открыта из словаря: линейный проход по переданному списку,
   *  начиная с нажатой карточки — а не по одному уроку. */
  function openReview(items: WordCategoryItem[], startIndex: number): void {
    showStudyOverlay(
      createLessonStudyView({
        words: toStudyCards(items),
        startIndex,
        mode: 'review',
        completedTitle: 'Просмотр завершён',
        emptyTitle: 'Нет карточек',
        emptySubtitle: 'В этом списке пока нет карточек.',
        closeLabel: 'К словарю',
        getRestart: () => ({ label: 'Смотреть заново', run: () => openReview(items, 0) }),
        onWordSeen: (ln, es) => markWordSeen(ln, es),
        onWordAction: answerWord,
        onBack: closeLesson,
      })
    )
  }

  /** Повторение выученных слов, которым подошёл срок (см. prepareReviews в progress.ts). */
  function openDueReview(): void {
    showStudyOverlay(
      createLessonStudyView({
        words: toStudyCards(getDueWords().slice(0, REVIEW_PORTION)),
        mode: 'review',
        completedTitle: 'Повторение готово!',
        emptyTitle: 'Повторять пока нечего',
        emptySubtitle: 'Слова сами появятся здесь, когда подойдёт срок.',
        getRestart: () => {
          const left = getDueWords().length
          return left ? { label: `Ещё ${wordsCount(Math.min(left, REVIEW_PORTION))}`, run: openDueReview } : null
        },
        isFamiliar: isWordFamiliar,
        onWordSeen: (ln, es) => markWordSeen(ln, es),
        onWordAction: answerWord,
        onBack: closeLesson,
      })
    )
  }

  function closeLesson(): void {
    lessonOverlay.classList.remove('is-open')
    lessonOverlay.setAttribute('aria-hidden', 'true')
    lessonOverlay.replaceChildren()
    main.classList.remove('is-hidden')
    nav.classList.remove('is-hidden')
    document.documentElement.classList.remove('lesson-open')
    document.removeEventListener('keydown', onLessonKeydown)
    // Список уроков — заново, с новыми счётчиками: урок могли пройти или начать.
    if (store.get() === '1') {
      const lesson = elementToRefocusOnClose?.dataset.lesson
      body.replaceChildren(lessonList())
      if (lesson) elementToRefocusOnClose = body.querySelector<HTMLElement>(`.section1-card[data-lesson="${lesson}"]`)
    }
    elementToRefocusOnClose?.focus()
    elementToRefocusOnClose = null
  }

  /** Карточка «Повторить: N слов» над уроками; нечего повторять — её нет. */
  function dueCard(): HTMLElement | null {
    const due = getDueWords().length
    if (!due) return null
    const card = el('button', { type: 'button', className: 'section1-due' }, [
      icon('repeat'),
      el('span', { className: 'section1-due-body' }, [
        el('span', { className: 'section1-due-title' }, [`Повторить: ${wordsCount(due)}`]),
        el('span', { className: 'section1-due-text' }, [
          due > REVIEW_PORTION
            ? `Подошёл срок. За раз — ${REVIEW_PORTION}.`
            : `Подошёл срок — вспомни, пока не ${plural(due, 'забылось', 'забылись', 'забылись')}.`,
        ]),
      ]),
    ])
    card.addEventListener('click', openDueReview)
    return card
  }

  function lessonList(): HTMLElement {
    const list = createSection1TopicList({
      onLessonSelect: openLesson,
      getLessonProgress: (lessonNumber) => getLessonMasteredCount(lessonNumber),
      getLessonPasses: (lessonNumber) => getLessonPasses(lessonNumber),
    })
    const due = dueCard()
    if (due) list.prepend(due)
    return list
  }

  function syncUi(tab: TabId): void {
    // В блоке 3 заголовок и подсказка не нужны — там сразу начинаются кнопки категорий,
    // остальным вкладкам текст оставляем как есть.
    const showHeader = tab !== '3'
    syncHomeBtn()
    headingRow.hidden = !showHeader
    heading.hidden = !showHeader
    hint.hidden = !showHeader
    heading.textContent = showHeader ? panelTitle(tab) : ''
    hint.textContent = showHeader ? panelHint(tab) : ''
    panel.setAttribute('aria-labelledby', `tab-${tab}`)

    body.replaceChildren()
    if (tab === '1') {
      body.appendChild(lessonList())
    } else if (tab === '2') {
      body.appendChild(createSetsPanel())
    } else if (tab === '3') {
      body.appendChild(createSection3Categories({ onOpenReview: openReview }))
    } else if (tab === '4') {
      body.appendChild(createSettingsPanel())
    } else {
      body.appendChild(defaultBody)
    }
    pulse(body, 'fx-fade-in')

    for (const id of TAB_IDS) {
      const b = tabElements.get(id)!
      const selected = id === tab
      b.setAttribute('aria-selected', String(selected))
      b.tabIndex = selected ? 0 : -1
    }
  }

  syncUi(store.get())
  store.subscribe(syncUi)

  root.append(main, nav, lessonOverlay)
}
