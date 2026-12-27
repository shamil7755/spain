import { ALL_LESSON_WORDS } from '../section1/lessons'
import { getLessonTitle } from '../section1'
import { flattenLessonWords } from '../section1/flattenLessonWords'
import { getCardImageSrc } from '../section1/cardImages'
import { icon, setIconText } from '../shared/icons'
import { wordsCount } from '../shared/plural'
import { playUiSound } from '../settings/uiSounds'
import { pulse } from '../settings/motion'
import { getToLearnWords, isWordToLearn, setWordToLearn } from '../section3/progress'
import { createVoiceMode, type VoiceAction } from '../voice/voiceMode'

type Field = 'image' | 'es' | 'ru'
type Row = { lessonNumber: number; es: string; ru: string; asset?: string }
/** 'learn' — список «Учить», число — номер урока. */
type View = 'learn' | number

const COLS_KEY = 'mnemonic-sets-columns-v1'
const VIEW_KEY = 'mnemonic-sets-view-v1'
const SHUFFLE_KEY = 'mnemonic-sets-shuffle-v1'

function rowKey(r: Row): string {
  return `${r.lessonNumber}:${r.es}`
}

/** Случайный порядок слов (Фишер — Йетс). Если вышел тот же, что был, — тасуем ещё раз. */
function shuffledOrder(list: Row[], previous: Map<string, number> | null): Map<string, number> {
  const keys = list.map(rowKey)
  const same = (): boolean => keys.every((k, i) => previous?.get(k) === i)
  for (let attempt = 0; attempt < 5; attempt++) {
    for (let i = keys.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1))
      ;[keys[i], keys[j]] = [keys[j], keys[i]]
    }
    if (keys.length < 2 || !previous || !same()) break
  }
  return new Map(keys.map((k, i) => [k, i]))
}

const LESSONS = ALL_LESSON_WORDS.filter((l) => l.groups.some((g) => g.entries.length > 0))

const FIELDS: Field[] = ['image', 'es', 'ru']

/** Голосом: после верного ответа — пауза до следующего слова (видно зелёную рамку). */
const VOICE_NEXT_OK_MS = 450
/** После второй ошибки — дольше: успеть прочитать правильный ответ. */
const VOICE_NEXT_BAD_MS = 1300

function loadCols(): Record<Field, boolean> {
  const def = { image: true, es: true, ru: true }
  try {
    const p = JSON.parse(localStorage.getItem(COLS_KEY) ?? 'null')
    if (p && typeof p === 'object') return { ...def, ...p }
  } catch {
    /* хранилище недоступно */
  }
  return def
}

function loadView(): View {
  const raw = localStorage.getItem(VIEW_KEY)
  if (raw === 'learn') return 'learn'
  const n = Number(raw)
  return LESSONS.some((l) => l.lessonNumber === n) ? n : (LESSONS[0]?.lessonNumber ?? 1)
}

function save(key: string, value: string): void {
  try {
    localStorage.setItem(key, value)
  } catch {
    /* приватный режим — настройка проживёт до перезагрузки */
  }
}

function make<K extends keyof HTMLElementTagNameMap>(tag: K, className: string, text?: string): HTMLElementTagNameMap[K] {
  const n = document.createElement(tag)
  n.className = className
  if (text !== undefined) n.textContent = text
  return n
}

/** Раздел «Наборы»: слова урока таблицей (картинка / испанский / русский) и список «Учить». */
export function createSetsPanel(): HTMLElement {
  const root = make('div', 'sets-root')
  const cols = loadCols()
  let view = loadView()

  // ---- Выбор: «Учить» + уроки ----
  const picker = make('div', 'sets-picker')
  const learnBtn = make('button', 'sets-chip sets-chip--learn')
  learnBtn.type = 'button'
  learnBtn.addEventListener('click', () => select('learn'))
  picker.append(learnBtn)
  const lessonBtns = new Map<number, HTMLButtonElement>()
  for (const l of LESSONS) {
    const b = make('button', 'sets-chip', `Урок ${l.lessonNumber}`)
    b.type = 'button'
    b.addEventListener('click', () => select(l.lessonNumber))
    lessonBtns.set(l.lessonNumber, b)
    picker.append(b)
  }

  // ---- Скрытие столбцов ----
  const toggles = make('div', 'sets-col-toggles')
  const colCfg: { field: Field; label: string }[] = [
    { field: 'image', label: 'Картинка' },
    { field: 'es', label: 'ES' },
    { field: 'ru', label: 'RU' },
  ]
  const toggleBtns = new Map<Field, HTMLButtonElement>()
  for (const c of colCfg) {
    const b = make('button', 'sets-col-toggle', c.label)
    if (c.field === 'image') setIconText(b, 'image', c.label)
    b.type = 'button'
    b.addEventListener('click', () => {
      cols[c.field] = !cols[c.field]
      save(COLS_KEY, JSON.stringify(cols))
      playUiSound('tap')
      syncToggles()
      renderTable()
      // Таблицу перестроили — проверяемое слово не должно потеряться за краем экрана.
      if (voice.state() !== 'off') paintActive(true)
    })
    toggleBtns.set(c.field, b)
    toggles.append(b)
  }

  // ---- Порядок слов: «Перемешать» / «По порядку» ----
  // Режим перемешивания запоминается: включил — и все уроки открываются вперемешку,
  // пока не нажмёшь «По порядку». Сам порядок держится, пока не нажмёшь «Перемешать»
  // ещё раз или не сменишь урок, — скрытие столбцов и отметки его не сбивают.
  const orderRow = make('div', 'sets-order')
  const shuffleBtn = make('button', 'sets-order-btn sets-order-btn--shuffle')
  shuffleBtn.type = 'button'
  const inOrderBtn = make('button', 'sets-order-btn')
  setIconText(inOrderBtn, 'list', 'По порядку')
  inOrderBtn.type = 'button'
  orderRow.append(shuffleBtn, inOrderBtn)

  let shuffleOn = false
  try {
    shuffleOn = localStorage.getItem(SHUFFLE_KEY) === '1'
  } catch {
    /* хранилище недоступно — по умолчанию по порядку */
  }
  /** Место каждого слова в текущем перемешивании; null — перемешать заново при показе. */
  let order: Map<string, number> | null = null

  shuffleBtn.addEventListener('click', () => {
    shuffleOn = true
    save(SHUFFLE_KEY, '1')
    order = shuffledOrder(rows(), order)
    playUiSound('tap')
    syncOrderBtns()
    renderTable()
    pulse(table, 'fx-fade-in')
    restartPassIfListening()
  })
  inOrderBtn.addEventListener('click', () => {
    shuffleOn = false
    save(SHUFFLE_KEY, '0')
    order = null
    playUiSound('tap')
    syncOrderBtns()
    renderTable()
    pulse(table, 'fx-fade-in')
    restartPassIfListening()
  })

  /** Порядок слов поменялся — голосом начинаем снова с верхнего. */
  function restartPassIfListening(): void {
    if (voice.state() === 'off') return
    startPass()
    voice.onCardShown()
  }

  function syncOrderBtns(): void {
    setIconText(shuffleBtn, 'shuffle', shuffleOn ? 'Перемешать ещё' : 'Перемешать')
    shuffleBtn.setAttribute('aria-pressed', String(shuffleOn))
    inOrderBtn.hidden = !shuffleOn
  }

  /** Слова текущего списка в показываемом порядке. */
  function orderedRows(): Row[] {
    const list = rows()
    if (!shuffleOn) return list
    if (!order) order = shuffledOrder(list, null)
    const pos = (r: Row): number => order!.get(rowKey(r)) ?? Number.MAX_SAFE_INTEGER
    return [...list].sort((a, b) => pos(a) - pos(b))
  }

  const summary = make('p', 'sets-summary')
  const table = make('div', 'sets-table')

  // ---- Голосовой режим: таблицу проговаривают сверху вниз ----
  // Проход начинается с верхнего слова при каждом включении (и заново при смене списка или
  // порядка). Слово, которое сейчас проверяем, подсвечено. Нажатие на другую строку — проверить
  // её (подсказка не открывается, откроет второе нажатие). После ответа на выбранное слово
  // проход продолжается с того места, где остановился, перепрыгивая уже отвеченные.
  /** Порядок прохода (ключи строк) и сами слова — запоминаются при старте прохода. */
  let passKeys: string[] = []
  let passRows = new Map<string, Row>()
  /** До какого слова прохода дошли (индекс в passKeys). */
  let passAt = 0
  /** Отвеченные в этом проходе — проход их перепрыгивает. */
  const passResult = new Map<string, VoiceAction>()
  /** Слово, которое сейчас проверяем; null — режим выключен или слова кончились. */
  let activeKey: string | null = null
  /** Ответ принят, через миг подсветка переедет на следующее слово. */
  let advancing = false
  let advanceTimer = 0
  /** Строки таблицы по ключу — заполняет renderTable. */
  const rowEls = new Map<string, HTMLElement>()

  const voice = createVoiceMode(
    {
      root,
      currentCard: () => {
        const r = activeKey ? passRows.get(activeKey) : undefined
        return r ? { es: r.es, ru: r.ru } : null
      },
      allCards: () => orderedRows().map((r) => ({ es: r.es, ru: r.ru })),
      isBusy: () => advancing,
      answer: (action) => {
        const r = activeKey ? passRows.get(activeKey) : undefined
        if (!r || advancing) return
        markRow(r, action)
        finishActive(action)
      },
      onModeChange: (state) => (state === 'off' ? endPass() : startPass()),
      onMiss: () => {
        const el = activeKey ? rowEls.get(activeKey) : undefined
        if (!el) return
        el.classList.remove('is-miss')
        void el.offsetWidth // перезапуск анимации
        el.classList.add('is-miss')
      },
      finishedText: () => {
        if (passKeys.length === 0) return 'В этом списке нет слов'
        let know = 0
        let learn = 0
        for (const v of passResult.values()) {
          if (v === 'know') know++
          else learn++
        }
        return `Список пройден: знаю ${know}, в «Учить» ${learn}`
      },
      learnText: (what, card, lang) => `✕ ${what} — правильно «${lang === 'es' ? card.es : card.ru}», слово в «Учить»`,
    },
    {
      buttonClass: 'sets-col-toggle sets-voice-toggle voice-toggle',
      statusClass: 'voice-status sets-voice',
      stopInStatus: true,
      holdOkMs: VOICE_NEXT_OK_MS + 50,
      holdBadMs: VOICE_NEXT_BAD_MS + 500,
    }
  )
  toggles.append(voice.button)

  function startPass(): void {
    window.clearTimeout(advanceTimer)
    advancing = false
    const list = orderedRows()
    passKeys = list.map(rowKey)
    passRows = new Map(list.map((r) => [rowKey(r), r]))
    passAt = 0
    passResult.clear()
    activeKey = nextInPass()
    root.classList.add('is-voice')
    paintActive(true)
  }

  function endPass(): void {
    window.clearTimeout(advanceTimer)
    advancing = false
    activeKey = null
    passKeys = []
    passRows = new Map()
    passResult.clear()
    root.classList.remove('is-voice')
    paintActive(false)
  }

  /** Первое неотвеченное слово прохода, начиная с того, где остановились. */
  function nextInPass(): string | null {
    while (passAt < passKeys.length) {
      const k = passKeys[passAt]!
      if (!passResult.has(k) && rowEls.has(k)) return k
      passAt++
    }
    return null
  }

  /** Слово ответили (голосом или кнопкой) — подсветка переезжает дальше. */
  function finishActive(action: VoiceAction): void {
    const key = activeKey
    if (!key) return
    passResult.set(key, action)
    rowEls.get(key)?.classList.add(action === 'know' ? 'is-hit' : 'is-fail')
    advancing = true
    window.clearTimeout(advanceTimer)
    advanceTimer = window.setTimeout(
      () => {
        advancing = false
        activeKey = nextInPass()
        paintActive(true)
        voice.onCardShown()
      },
      action === 'know' ? VOICE_NEXT_OK_MS : VOICE_NEXT_BAD_MS
    )
  }

  /** Нажали на строку, пока слушаем: проверять это слово, потом — обратно к проходу. */
  function pickRow(key: string): void {
    window.clearTimeout(advanceTimer)
    advancing = false
    activeKey = key
    playUiSound('tap')
    paintActive(false)
    voice.onCardShown()
  }

  function paintActive(scroll: boolean): void {
    for (const [k, el] of rowEls) {
      const on = k === activeKey
      el.classList.toggle('is-active', on)
      if (!on) el.classList.remove('is-hit', 'is-fail', 'is-miss')
    }
    if (scroll && activeKey) scrollToRow(rowEls.get(activeKey))
  }

  /** Держим подсвеченное слово на виду: не под строкой состояния и не под нижним меню. */
  function scrollToRow(el: HTMLElement | undefined): void {
    if (!el) return
    const box = el.getBoundingClientRect()
    const nav = document.querySelector<HTMLElement>('.app-bottom-nav')
    const bottomGap = (nav?.offsetHeight ?? 0) + (voice.status.hidden ? 0 : voice.status.offsetHeight) + 24
    if (box.top >= 70 && box.bottom <= window.innerHeight - bottomGap) return
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    el.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' })
  }

  /** Отметка «знаю» / «не знаю» — одна для кнопок ✓ ✕ и для ответа голосом. */
  function markRow(r: Row, action: VoiceAction): void {
    const row = rowEls.get(rowKey(r))
    setWordToLearn(r.lessonNumber, r.es, action === 'learn')
    playUiSound(action)
    if (action === 'know' && view === 'learn') {
      // Из списка «Учить» знакомое слово уходит.
      row?.classList.add('is-leaving')
      setTimeout(() => {
        syncPicker()
        renderTable()
      }, 220)
      return
    }
    row?.classList.toggle('is-known', action === 'know')
    row?.classList.toggle('is-learn', action === 'learn')
    syncPicker()
    refreshSummary()
  }

  function onMarkButton(r: Row, action: VoiceAction): void {
    markRow(r, action)
    if (voice.state() === 'off') return
    const key = rowKey(r)
    if (key === activeKey && !advancing) {
      voice.onAnswered()
      finishActive(action)
    } else {
      passResult.set(key, action)
    }
  }

  root.append(picker, toggles, orderRow, summary, table, voice.status)

  function syncToggles(): void {
    for (const [f, b] of toggleBtns) b.setAttribute('aria-pressed', String(cols[f]))
  }

  function syncPicker(): void {
    setIconText(learnBtn, 'pin', `Учить · ${getToLearnWords().length}`)
    learnBtn.setAttribute('aria-pressed', String(view === 'learn'))
    for (const [n, b] of lessonBtns) b.setAttribute('aria-pressed', String(view === n))
  }

  function select(next: View): void {
    if (next === view) return
    view = next
    order = null
    save(VIEW_KEY, String(view))
    playUiSound('tab')
    syncPicker()
    renderTable()
    if (voice.state() !== 'off') {
      startPass()
      voice.reload()
    }
  }

  function rows(): Row[] {
    if (view === 'learn') return getToLearnWords()
    const lesson = LESSONS.find((l) => l.lessonNumber === view)
    return lesson ? flattenLessonWords(lesson).map((w) => ({ ...w, lessonNumber: lesson.lessonNumber })) : []
  }

  function cell(field: Field, r: Row): HTMLElement {
    const c = make('div', `sets-cell sets-cell--${field}`)
    if (field === 'image') {
      const src = getCardImageSrc(r.lessonNumber, r.es, r.asset)
      if (src) {
        const img = document.createElement('img')
        img.src = src
        img.alt = ''
        img.loading = 'lazy'
        img.decoding = 'async'
        c.append(img)
      } else {
        c.append(make('span', 'sets-noimg', '—'))
      }
      const eye = make('span', 'sets-eye')
      eye.append(icon('eye'))
      c.append(eye)
    } else {
      c.textContent = field === 'es' ? r.es : r.ru
      if (field === 'es') c.lang = 'es'
    }
    return c
  }

  function renderTable(): void {
    const list = orderedRows()
    table.replaceChildren()
    rowEls.clear()
    if (view === 'learn') {
      summary.textContent = list.length
        ? `Слов к изучению: ${list.length}. «Знаю» убирает слово из списка.`
        : ''
    } else {
      const marked = list.filter((r) => isWordToLearn(r.lessonNumber, r.es)).length
      summary.textContent = `${getLessonTitle(view)} · ${wordsCount(list.length)}${marked ? ` · в «Учить»: ${marked}` : ''}`
    }
    if (list.length === 0) {
      table.append(
        make(
          'div',
          'sets-empty',
          view === 'learn' ? 'Здесь пусто. Сюда попадают слова, на которые ответил «учить» в уроке, и те, что отметил ✕ «не знаю».' : 'В этом уроке пока нет слов.'
        )
      )
      return
    }

    for (const r of list) {
      const key = rowKey(r)
      const row = make('div', 'sets-row')
      if (view !== 'learn' && isWordToLearn(r.lessonNumber, r.es)) row.classList.add('is-learn')
      if (passResult.get(key) === 'know') row.classList.add('is-known')
      if (key === activeKey) row.classList.add('is-active')
      rowEls.set(key, row)

      const know = make('button', 'sets-mark sets-mark--know')
      know.append(icon('check'))
      know.type = 'button'
      know.setAttribute('aria-label', `Знаю: ${r.es}`)
      const dunno = make('button', 'sets-mark sets-mark--dunno')
      dunno.append(icon('cross'))
      dunno.type = 'button'
      dunno.setAttribute('aria-label', `Не знаю: ${r.es}`)

      const content = make('div', 'sets-content is-clickable')
      const cells: Partial<Record<Field, HTMLElement>> = {}
      for (const f of FIELDS) {
        const c = cell(f, r)
        if (!cols[f]) c.classList.add('is-hidden')
        cells[f] = c
        content.append(c)
      }

      // Клик по строке открывает скрытые столбцы в ней, повторный — снова прячет.
      // Пока слушаем голос, первый клик по другой строке только выбирает её для проверки.
      const anyHidden = FIELDS.some((f) => !cols[f])
      content.addEventListener('click', () => {
        if (voice.state() !== 'off' && key !== activeKey) {
          pickRow(key)
          return
        }
        if (!anyHidden) return
        const open = row.classList.toggle('is-revealed')
        for (const f of FIELDS) {
          if (!cols[f]) cells[f]!.classList.toggle('is-hidden', !open)
        }
      })

      know.addEventListener('click', () => onMarkButton(r, 'know'))
      dunno.addEventListener('click', () => onMarkButton(r, 'learn'))

      row.append(know, content, dunno)
      table.append(row)
    }
  }

  function refreshSummary(): void {
    if (view === 'learn') return
    const list = rows()
    const marked = list.filter((r) => isWordToLearn(r.lessonNumber, r.es)).length
    summary.textContent = `${getLessonTitle(view)} · ${wordsCount(list.length)}${marked ? ` · в «Учить»: ${marked}` : ''}`
  }

  syncToggles()
  syncOrderBtns()
  syncPicker()
  renderTable()
  return root
}
