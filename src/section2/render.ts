import { ALL_LESSON_WORDS } from '../section1/lessons'
import { getLessonTitle } from '../section1'
import { flattenLessonWords } from '../section1/flattenLessonWords'
import { getCardImageSrc } from '../section1/cardImages'
import { playUiSound } from '../settings/uiSounds'
import { pulse } from '../settings/motion'
import { getToLearnWords, isWordToLearn, setWordToLearn } from '../section3/progress'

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
    { field: 'image', label: '🖼 Картинка' },
    { field: 'es', label: 'ES' },
    { field: 'ru', label: 'RU' },
  ]
  const toggleBtns = new Map<Field, HTMLButtonElement>()
  for (const c of colCfg) {
    const b = make('button', 'sets-col-toggle', c.label)
    b.type = 'button'
    b.addEventListener('click', () => {
      cols[c.field] = !cols[c.field]
      save(COLS_KEY, JSON.stringify(cols))
      playUiSound('tap')
      syncToggles()
      renderTable()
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
  const inOrderBtn = make('button', 'sets-order-btn', '↩ По порядку')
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
  })
  inOrderBtn.addEventListener('click', () => {
    shuffleOn = false
    save(SHUFFLE_KEY, '0')
    order = null
    playUiSound('tap')
    syncOrderBtns()
    renderTable()
    pulse(table, 'fx-fade-in')
  })

  function syncOrderBtns(): void {
    shuffleBtn.textContent = shuffleOn ? '🔀 Перемешать ещё' : '🔀 Перемешать'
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
  root.append(picker, toggles, orderRow, summary, table)

  function syncToggles(): void {
    for (const [f, b] of toggleBtns) b.setAttribute('aria-pressed', String(cols[f]))
  }

  function syncPicker(): void {
    learnBtn.textContent = `📌 Учить · ${getToLearnWords().length}`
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
      const eye = make('span', 'sets-eye', '👁')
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
    if (view === 'learn') {
      summary.textContent = list.length
        ? `Слов к изучению: ${list.length}. «Знаю» убирает слово из списка.`
        : ''
    } else {
      const marked = list.filter((r) => isWordToLearn(r.lessonNumber, r.es)).length
      summary.textContent = `${getLessonTitle(view)} · ${list.length} слов${marked ? ` · в «Учить»: ${marked}` : ''}`
    }
    if (list.length === 0) {
      table.append(
        make(
          'div',
          'sets-empty',
          view === 'learn' ? 'Здесь пусто. Нажимай ✕ «не знаю» у слов в уроках — они соберутся тут.' : 'В этом уроке пока нет слов.'
        )
      )
      return
    }

    for (const r of list) {
      const row = make('div', 'sets-row')
      if (view !== 'learn' && isWordToLearn(r.lessonNumber, r.es)) row.classList.add('is-learn')

      const know = make('button', 'sets-mark sets-mark--know', '✓')
      know.type = 'button'
      know.setAttribute('aria-label', `Знаю: ${r.es}`)
      const dunno = make('button', 'sets-mark sets-mark--dunno', '✕')
      dunno.type = 'button'
      dunno.setAttribute('aria-label', `Не знаю: ${r.es}`)

      const content = make('div', 'sets-content')
      const cells: Partial<Record<Field, HTMLElement>> = {}
      for (const f of ['image', 'es', 'ru'] as Field[]) {
        const c = cell(f, r)
        if (!cols[f]) c.classList.add('is-hidden')
        cells[f] = c
        content.append(c)
      }

      // Клик по строке открывает скрытые столбцы в ней, повторный — снова прячет.
      const anyHidden = (['image', 'es', 'ru'] as Field[]).some((f) => !cols[f])
      if (anyHidden) {
        content.classList.add('is-clickable')
        content.addEventListener('click', () => {
          const open = row.classList.toggle('is-revealed')
          for (const f of ['image', 'es', 'ru'] as Field[]) {
            if (!cols[f]) cells[f]!.classList.toggle('is-hidden', !open)
          }
        })
      }

      know.addEventListener('click', () => {
        setWordToLearn(r.lessonNumber, r.es, false)
        playUiSound('know')
        if (view === 'learn') {
          row.classList.add('is-leaving')
          setTimeout(() => {
            syncPicker()
            renderTable()
          }, 220)
        } else {
          row.classList.remove('is-learn')
          row.classList.add('is-known')
          syncPicker()
          refreshSummary()
        }
      })
      dunno.addEventListener('click', () => {
        setWordToLearn(r.lessonNumber, r.es, true)
        playUiSound('learn')
        row.classList.remove('is-known')
        row.classList.add('is-learn')
        syncPicker()
        refreshSummary()
      })

      row.append(know, content, dunno)
      table.append(row)
    }
  }

  function refreshSummary(): void {
    if (view === 'learn') return
    const list = rows()
    const marked = list.filter((r) => isWordToLearn(r.lessonNumber, r.es)).length
    summary.textContent = `${getLessonTitle(view)} · ${list.length} слов${marked ? ` · в «Учить»: ${marked}` : ''}`
  }

  syncToggles()
  syncOrderBtns()
  syncPicker()
  renderTable()
  return root
}
