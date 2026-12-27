import type { LessonPractice } from './types'
import { parsePractice, practiceSignature, shuffle, type ParsedPhrase, type Sentence } from './phrases'
import {
  GROUP_TITLE,
  analyze,
  focusPhrases,
  loadStats,
  phraseKind,
  pickPortion,
  practiceSaved,
  recordAttempt,
  recordGrade,
  recordConfusion,
  saveStats,
  shakyPhrases,
  type Analysis,
  type Group,
  type StatItem,
} from './stats'
import { playTheoryAudio, stopTheoryAudio, theoryAudioSrc } from '../theory/theoryAudio'
import { icon, type IconName } from '../../shared/icons'
import { plural } from '../../shared/plural'
import { playUiSound } from '../../settings/uiSounds'

/*
 * Практика урока, как в «Полиглоте»: по-русски фраза — по-испански собираешь её из слов,
 * по одному слову: верное встаёт в строку, неверное трясётся и считается ошибкой.
 * В уроке сотни фраз, за подход — 100: сначала основные, потом те, что ещё не попадались.
 * Фразу с ошибкой спросим ещё раз через несколько фраз. Можно выйти в любой момент —
 * подход продолжится с того же места.
 * Каждая ошибка идёт в «Разбор ошибок»: где слабые места (темы, лица, глаголы) и
 * тренировка только по ним — на новых фразах тех же тем.
 */

export type PracticeViewOptions = {
  lessonNumber: number
  /** Загрузка фраз урока. */
  load: () => Promise<LessonPractice>
  /** Открыть правило в теории: id раздела. */
  onTheory?: (sectionId: string) => void
}

export const STORAGE_KEY = 'mnemonic-practice-v3'
/** Прошлая версия: один проход по 100 основным фразам, по их номерам. */
const OLD_STORAGE_KEY = 'mnemonic-practice-v2'
export const FOCUS_KEY = 'mnemonic-practice-focus-v2'
/** Сколько фраз в подходе. */
const PORTION = 100
/** Через сколько фраз вернуть фразу с ошибкой. */
const RETRY_GAP = 5
/** Сколько фраз в тренировке слабых мест. */
const FOCUS_LIMIT = 40

/**
 * Подход: фразы (их испанские ответы) по порядку, где сейчас, ошибки с первого раза,
 * что уже вернули на повтор; size — сколько разных фраз.
 */
type Run = {
  queue: string[]
  pos: number
  first: Record<string, number>
  retried: string[]
  size: number
}

type MainSession = {
  /** Текущий подход или null, если не начат. */
  run: Run | null
  /** Итог прошлого подхода: сколько без ошибок и из скольких. */
  last?: number
  lastSize?: number
  /** Сколько подходов пройдено. */
  rounds?: number
}

type FocusRun = Run & { label: string }

type OldSession = {
  sig?: string
  queue?: number[]
  pos?: number
  first?: Record<string, number>
  retried?: number[]
  last?: number
}

function loadMap<T>(key: string): Record<string, T> {
  try {
    const raw = JSON.parse(localStorage.getItem(key) ?? '{}') as unknown
    return raw && typeof raw === 'object' ? (raw as Record<string, T>) : {}
  } catch {
    return {}
  }
}

function saveIn<T>(key: string, lessonNumber: number, value: T | null): void {
  try {
    const all = loadMap<T>(key)
    if (value === null) delete all[lessonNumber]
    else all[lessonNumber] = value
    localStorage.setItem(key, JSON.stringify(all))
  } catch {
    /* ignore */
  }
  practiceSaved(lessonNumber)
}

/** Подход из хранилища: только фразы, которые ещё есть в уроке. */
function cleanRun<T extends Run>(r: Partial<T> | null | undefined, known: ReadonlyMap<string, unknown>): T | null {
  if (!r || !Array.isArray(r.queue) || !Number.isInteger(r.pos) || typeof r.first !== 'object' || r.first === null) {
    return null
  }
  const queue = r.queue.filter((k): k is string => typeof k === 'string' && known.has(k))
  if (!queue.length) return null
  const pos = Math.min(queue.length, Math.max(0, r.pos ?? 0))
  const retried = Array.isArray(r.retried) ? r.retried.filter((k) => typeof k === 'string' && known.has(k)) : []
  const first: Record<string, number> = {}
  for (const [k, n] of Object.entries(r.first)) if (known.has(k) && typeof n === 'number') first[k] = n
  const size = new Set(queue).size
  return { ...(r as T), queue, pos, first, retried, size }
}

function newRun(keys: string[]): Run {
  return { queue: [...keys], pos: 0, first: {}, retried: [], size: new Set(keys).size }
}

function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className?: string,
  ...children: (Node | string)[]
): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  node.append(...children)
  return node
}

function button(className: string, ...children: (Node | string)[]): HTMLButtonElement {
  const b = el('button', className, ...children)
  b.type = 'button'
  return b
}

function shake(node: HTMLElement): void {
  node.classList.remove('is-shake')
  void node.offsetWidth
  node.classList.add('is-shake')
}

const phrasesWord = (n: number): string => plural(n, 'фраза', 'фразы', 'фраз')
/** 1085 → «1 085». */
const fmt = (n: number): string => n.toLocaleString('ru-RU')

const KIND_LABEL: Record<'yes' | 'no' | 'q' | 'cmd', [IconName, string]> = {
  yes: ['check', 'Утверждение'],
  no: ['minus', 'Отрицание'],
  q: ['question', 'Вопрос'],
  cmd: ['exclaim', 'Команда'],
}

function sentenceText(s: Sentence): string {
  return `${s.open}${s.words.join(' ')}${s.close}`
}

export function createPracticeView({ lessonNumber, load, onTheory }: PracticeViewOptions): HTMLElement {
  const view = el('div', 'pr-view')
  view.setAttribute('role', 'tabpanel')
  view.setAttribute('aria-label', 'Практика урока')

  function start(): void {
    view.replaceChildren(el('p', 'pr-loading', 'Загружаю фразы урока…'))
    load()
      .then((practice) => mountPractice(view, lessonNumber, practice, onTheory))
      .catch(() => {
        const again = button('pr-secondary', 'Попробовать ещё раз')
        again.addEventListener('click', () => start())
        view.replaceChildren(
          el('div', 'pr-intro', el('p', 'pr-lead', 'Не удалось загрузить фразы урока. Проверь интернет.'), again)
        )
      })
  }
  start()
  return view
}

function mountPractice(
  view: HTMLElement,
  lessonNumber: number,
  practice: LessonPractice,
  onTheory?: (sectionId: string) => void
): void {
  const phrases = parsePractice(practice)
  const total = phrases.length
  const byKey = new Map(phrases.map((p) => [p.key, p]))
  const portion = Math.min(PORTION, total)
  // Прошлая версия хранила прогресс по номерам 100 основных фраз — переносим.
  const oldSig = practiceSignature(practice)
  const coreKeys = practice.phrases.map((p) => p.es.trim())
  const stats = loadStats(lessonNumber, { sig: oldSig, keys: coreKeys })

  let session = loadMain()
  let focus = loadFocus()

  function loadMain(): MainSession {
    const s = loadMap<MainSession>(STORAGE_KEY)[lessonNumber]
    if (s && typeof s === 'object') return { ...s, run: cleanRun<Run>(s.run, byKey) }
    const old = loadMap<OldSession>(OLD_STORAGE_KEY)[lessonNumber]
    if (old && old.sig === oldSig && Array.isArray(old.queue)) {
      const key = (i: unknown): string | undefined => coreKeys[Number(i)]
      const first: Record<string, number> = {}
      for (const [i, n] of Object.entries(old.first ?? {})) {
        const k = key(i)
        if (k) first[k] = n
      }
      const run = cleanRun<Run>(
        {
          queue: old.queue.map(key).filter((k): k is string => !!k),
          pos: old.pos ?? 0,
          first,
          retried: (old.retried ?? []).map(key).filter((k): k is string => !!k),
        },
        byKey
      )
      if (run && run.pos < run.queue.length) return { run }
      return { run: null, last: old.last, lastSize: old.last !== undefined ? coreKeys.length : undefined, rounds: 1 }
    }
    return { run: null }
  }

  function loadFocus(): FocusRun | null {
    const f = cleanRun<FocusRun>(loadMap<FocusRun>(FOCUS_KEY)[lessonNumber], byKey)
    return f && f.pos < f.queue.length && typeof f.label === 'string' ? f : null
  }

  const saveMain = (): void => saveIn(STORAGE_KEY, lessonNumber, session)
  const saveFocus = (): void => saveIn(FOCUS_KEY, lessonNumber, focus)

  const doneOf = (run: Run): number => Object.keys(run.first).length
  const cleanOf = (run: Run): number => Object.values(run.first).filter((n) => n === 0).length
  const seenCount = (): number => phrases.filter((p) => (stats.h[p.key] ?? '').length > 0).length

  function startMain(): void {
    session.run = newRun(pickPortion(phrases, stats, portion))
    saveMain()
    play('main')
  }

  /** Тренировка: фразы спрашиваем в том порядке, в каком их дали (сначала — с ошибками). */
  function startFocus(keys: string[], label: string): void {
    if (!keys.length) return
    focus = { ...newRun(keys), label }
    saveFocus()
    play('focus')
  }

  /* ---------- Начало ---------- */

  function showIntro(): void {
    stopTheoryAudio()
    view.classList.remove('is-round')
    const run = session.run
    const seen = seenCount()
    const box = el(
      'div',
      'pr-intro',
      el('p', 'th-kicker', `Урок ${lessonNumber} · практика`),
      el('h2', 'th-title', 'Собери фразу'),
      el(
        'p',
        'pr-lead',
        `В уроке ${fmt(total)} ${phrasesWord(total)}, за подход — ${portion}: сначала те, что ещё не попадались. ` +
          'Переводи с русского на испанский: нажимай на слова по порядку. Среди слов есть лишние. ' +
          'Фразу с ошибкой спросим ещё раз чуть позже.'
      )
    )

    const fill = el('span', 'pr-progress-fill')
    fill.style.width = `${(seen / Math.max(1, total)) * 100}%`
    const progress = el(
      'div',
      'pr-progress',
      el(
        'p',
        'pr-progress-text',
        el('b', '', `${fmt(seen)} из ${fmt(total)}`),
        seen ? ` ${plural(total, 'фразы', 'фраз', 'фраз')} урока уже попадались` : ' · ещё не начато'
      ),
      el('span', 'pr-progress-bar', fill)
    )
    if (run) {
      const done = doneOf(run)
      progress.append(
        el(
          'p',
          'pr-progress-best',
          `Подход ${(session.rounds ?? 0) + 1}: ${done} из ${run.size}` + (done ? ` · без ошибок ${cleanOf(run)}` : '')
        )
      )
    } else if (session.last !== undefined && session.lastSize) {
      progress.append(el('p', 'pr-progress-best', `Прошлый подход: ${session.last} из ${session.lastSize} без ошибок`))
    }
    box.append(progress)

    if (run) {
      const resume = button('pr-start', `Продолжить · ${doneOf(run) + 1}-я фраза из ${run.size}`)
      resume.addEventListener('click', () => play('main'))
      const fresh = button('pr-secondary', `Начать новый подход: ${portion} ${phrasesWord(portion)}`)
      fresh.addEventListener('click', () => startMain())
      box.append(resume, fresh)
    } else {
      const label = session.rounds || seen ? `Следующие ${portion} ${phrasesWord(portion)}` : `Начать: ${portion} ${phrasesWord(portion)}`
      const go = button('pr-start', label)
      go.addEventListener('click', () => startMain())
      box.append(go)
    }

    box.append(statsCard())
    box.append(el('p', 'pr-foot', 'Можно выйти в любой момент — продолжишь с того же места.'))
    view.replaceChildren(box)
    view.scrollTop = 0
  }

  /** Карточка «Разбор ошибок» на первом экране: слабые места и кнопка тренировки. */
  function statsCard(): HTMLElement {
    const a = analyze(phrases, practice, stats)
    const card = el('div', 'pr-stats-card', el('p', 'pr-stats-title', icon('chart'), ' Разбор ошибок'))
    if (focus) {
      const go = button('pr-focus-btn', icon('target'), ` Продолжить: ${focus.label} · ${doneOf(focus)} из ${focus.size}`)
      go.addEventListener('click', () => play('focus'))
      card.append(go)
    }
    if (!a.tried) {
      card.append(el('p', 'pr-stats-empty', 'Здесь появятся темы, где ты ошибаешься, — и тренировка только по ним.'))
      return card
    }
    if (a.weak.length) {
      card.append(
        el('p', 'pr-stats-sub', 'Слабые места:'),
        el(
          'div',
          'pr-weak-chips',
          ...a.weak.slice(0, 4).map((it) => el('span', 'pr-weak-chip', it.title, el('b', '', ` ${Math.round(it.rate * 100)}%`)))
        )
      )
    } else {
      card.append(
        el(
          'p',
          'pr-stats-sub',
          a.shaky ? `Ошибки пока редкие: ${a.shaky} ${phrasesWord(a.shaky)} с ошибкой.` : 'Слабых мест нет — так держать!'
        )
      )
    }
    const train = trainButton(a)
    if (train) card.append(train)
    const more = button('pr-secondary pr-stats-more', 'Подробнее →')
    more.addEventListener('click', () => showStats())
    card.append(more)
    return card
  }

  /** «Тренировать слабые места» — или фразы с ошибками, если слабых мест ещё нет. */
  function trainButton(a: Analysis): HTMLButtonElement | null {
    const keys = a.weak.length
      ? focusPhrases(a.weak, phrases, stats, FOCUS_LIMIT)
      : shuffle(shakyPhrases(phrases, stats)).slice(0, FOCUS_LIMIT)
    if (!keys.length) return null
    const label = a.weak.length ? 'слабые места' : 'фразы с ошибками'
    const text = a.weak.length ? 'Тренировать' : 'Повторить ошибки'
    const b = button('pr-start pr-train', icon('target'), ` ${text} · ${keys.length} ${phrasesWord(keys.length)}`)
    b.addEventListener('click', () => startFocus(keys, label))
    return b
  }

  /* ---------- Разбор ошибок ---------- */

  /** Строка ветки: доля ошибок; withActions — кнопки «Тренировать» и «Правило». */
  function statRow(it: StatItem, withActions = false): HTMLElement {
    const fill = el('span', 'pr-stat-fill')
    fill.style.width = `${Math.max(4, Math.round(it.rate * 100))}%`
    const row = el(
      'div',
      `pr-stat-row${it.weak ? ' is-weak' : it.rate < 0.15 ? ' is-good' : ''}`,
      el(
        'div',
        'pr-stat-head',
        el('span', 'pr-stat-name', it.title),
        el('span', 'pr-stat-rate', it.tries ? `${Math.round(it.rate * 100)}%` : '—')
      ),
      el('span', 'pr-stat-bar', fill),
      el(
        'p',
        'pr-stat-meta',
        `ошибок ${it.errs} из ${it.tries} ${plural(it.tries, 'попытки', 'попыток', 'попыток')} · ` +
          `${fmt(it.phrases.length)} ${phrasesWord(it.phrases.length)} в уроке`
      )
    )
    if (!withActions) return row
    const actions = el('div', 'pr-stat-actions')
    const train = button('pr-mini', icon('target'), ' Тренировать')
    train.addEventListener('click', () => startFocus(focusPhrases([it], phrases, stats, FOCUS_LIMIT), it.title))
    actions.append(train)
    if (it.section && onTheory) {
      const section = it.section
      const rule = button('pr-mini', icon('book'), ' Правило')
      rule.addEventListener('click', () => {
        playUiSound('tap')
        onTheory(section)
      })
      actions.append(rule)
    }
    row.append(actions)
    return row
  }

  function showStats(): void {
    stopTheoryAudio()
    playUiSound('tap')
    view.classList.remove('is-round')
    const a = analyze(phrases, practice, stats)
    const back = button('pr-secondary', '← К практике')
    back.addEventListener('click', () => {
      playUiSound('tap')
      showIntro()
    })
    const box = el(
      'div',
      'pr-statsview',
      el('p', 'th-kicker', `Урок ${lessonNumber} · практика`),
      el('h2', 'th-title', icon('chart'), ' Разбор ошибок')
    )
    if (!a.tried) {
      box.append(
        el('p', 'pr-lead', 'Пока пусто: реши несколько фраз — и здесь будет видно, какие темы, лица и глаголы даются труднее.'),
        back
      )
      view.replaceChildren(box)
      view.scrollTop = 0
      return
    }
    box.append(
      el(
        'p',
        'pr-lead',
        `Решал ${fmt(a.tried)} из ${fmt(total)} ${phrasesWord(total)}. Сейчас с ошибкой: ${a.shaky}. ` +
          'Считаются последние 4 попытки каждой фразы: исправишься — тема уйдёт из слабых.'
      )
    )

    box.append(el('h3', 'pr-stats-h', icon('warn'), ' Слабые места'))
    if (a.weak.length) box.append(...a.weak.map((it) => statRow(it, true)))
    else box.append(el('p', 'pr-stats-empty', 'Нет: ни в одной теме ошибок не больше, чем в каждой четвёртой попытке.'))
    const train = trainButton(a)
    if (train) box.append(train)

    if (a.confusions.length) {
      box.append(
        el('h3', 'pr-stats-h', icon('shuffle'), ' Частые путаницы'),
        el(
          'ul',
          'pr-confusions',
          ...a.confusions.map((c) => {
            const need = el('b', 'pr-cx-need', c.need)
            const got = el('s', 'pr-cx-got', c.got)
            need.lang = 'es'
            got.lang = 'es'
            return el('li', 'pr-cx', el('span', '', 'нужно ', need, ' — нажимал ', got), el('span', 'pr-cx-n', `${c.n}×`))
          })
        )
      )
    }

    const groups: Group[] = ['topic', 'who', 'kind', 'verb']
    for (const group of groups) {
      let list = a.items.filter((it) => it.group === group && it.tries > 0)
      if (group === 'verb') list = list.filter((it) => it.errs > 0).slice(0, 10)
      if (!list.length) continue
      const title = group === 'verb' ? `${GROUP_TITLE[group]} с ошибками` : GROUP_TITLE[group]
      box.append(el('h3', 'pr-stats-h', title), ...list.map((it) => statRow(it)))
    }
    box.append(back)
    view.replaceChildren(box)
    view.scrollTop = 0
  }

  /* ---------- Подход ---------- */

  function play(mode: 'main' | 'focus'): void {
    const run: Run | null = mode === 'main' ? session.run : focus
    if (!run) return
    playUiSound('tap')
    const size = run.size
    const save = mode === 'main' ? saveMain : saveFocus

    const count = el('span', 'pr-count')
    const score = el('span', 'pr-tally')
    const bar = el('span', 'pr-bar-fill')
    const quit = button('pr-quit', icon('cross'))
    quit.setAttribute('aria-label', 'Выйти: прогресс сохранится')
    quit.addEventListener('click', () => {
      playUiSound('tap')
      showIntro()
    })
    const top = el('div', 'pr-top', count, el('span', 'pr-bar', bar), score, quit)
    const stage = el('div', 'pr-stage')
    const round = el('div', 'pr-round')
    if (mode === 'focus' && focus) round.append(el('p', 'pr-focus-label', icon('target'), ` Тренировка: ${focus.label}`))
    round.append(top, stage)
    view.replaceChildren(round)
    view.classList.add('is-round')

    const syncTop = (): void => {
      const done = doneOf(run)
      const retry = run.first[run.queue[run.pos] ?? ''] !== undefined
      count.textContent = `${Math.min(size, retry ? done : done + 1)} / ${size}`
      bar.style.width = `${(done / Math.max(1, size)) * 100}%`
      syncTally()
    }
    const syncTally = (): void => {
      const firsts = Object.values(run.first)
      const ok = firsts.filter((e) => e === 0).length
      score.replaceChildren(el('b', 'pr-tally-ok', `✓ ${ok}`), el('b', 'pr-tally-bad', `✗ ${firsts.length - ok}`))
      score.setAttribute('aria-label', `без ошибок ${ok}, с ошибками ${firsts.length - ok}`)
    }

    function next(): void {
      if (run!.pos >= run!.queue.length) {
        finish()
        return
      }
      const key = run!.queue[run!.pos]!
      const phrase = byKey.get(key)
      if (!phrase) {
        run!.pos++
        next()
        return
      }
      const retry = run!.first[key] !== undefined
      syncTop()
      stage.replaceChildren(
        phraseCard(
          phrase,
          retry,
          (errors) => {
            if (run!.first[key] === undefined) {
              run!.first[key] = errors
              recordGrade(stats, errors)
              if (errors > 0 && !run!.retried.includes(key)) {
                run!.retried.push(key)
                run!.queue.splice(Math.min(run!.queue.length, run!.pos + 1 + RETRY_GAP), 0, key)
              }
            }
            run!.pos++
            if (run!.pos >= run!.queue.length) {
              if (mode === 'main') {
                // Подход пройден: итог запоминаем, следующий подход — новые фразы.
                session.last = cleanOf(run!)
                session.lastSize = run!.size
                session.rounds = (session.rounds ?? 0) + 1
                session.run = null
              } else focus = null
            }
            save()
            recordAttempt(stats, key, errors)
            saveStats(lessonNumber, stats)
            bar.style.width = `${(doneOf(run!) / Math.max(1, size)) * 100}%`
            syncTally()
          },
          () => next()
        )
      )
      view.scrollTop = 0
    }

    function finish(): void {
      if (mode === 'main') {
        showResult(run!, () => startMain())
        return
      }
      showResult(run!, null, (run as FocusRun).label)
    }

    next()
  }

  /** Одна фраза: русский текст, строка ответа и слова. onSolved — собрана, onNext — «Дальше». */
  function phraseCard(p: ParsedPhrase, retry: boolean, onSolved: (errors: number) => void, onNext: () => void): HTMLElement {
    const main = p.answers[0]!
    const card = el('div', 'pr-card')
    const [kindIcon, kindLabel] = KIND_LABEL[phraseKind(main)]
    const kind = el('p', 'pr-kind', icon(kindIcon), ` ${kindLabel}`)
    if (retry) kind.append(el('span', 'pr-retry', icon('repeat'), ' ещё раз'))
    card.append(kind, el('p', 'pr-ru', p.phrase.ru))
    if (p.phrase.hint) card.append(el('p', 'pr-hint', p.phrase.hint))

    const slots = el('span', 'pr-slots')
    const line = el('div', 'pr-line is-empty')
    line.lang = 'es'
    if (main.open) line.append(el('span', 'pr-mark', main.open))
    const placeholder = el('span', 'pr-placeholder', 'нажимай на слова по порядку')
    placeholder.lang = 'ru'
    line.append(placeholder, slots, el('span', main.close === '.' ? 'pr-mark pr-dot' : 'pr-mark', main.close))

    const pool = el('div', 'pr-pool')
    pool.lang = 'es'
    const help = button('pr-help', icon('bulb'), ' Подсказать слово')
    const after = el('div', 'pr-after')
    after.hidden = true
    card.append(line, pool, el('div', 'pr-actions', help))

    // Верные варианты, которые ещё подходят к уже поставленным словам. Основной — первый.
    let alive: Sentence[] = [...p.answers]
    let placed = 0
    let errors = 0
    let done = false
    const tiles: HTMLButtonElement[] = []

    const expected = (): string | undefined => alive[0]?.keys[placed]
    const fits = (key: string): boolean => alive.some((s) => s.keys[placed] === key)

    function hintNext(): void {
      const want = expected()
      let shown = false
      for (const t of tiles) {
        const on = !shown && !t.classList.contains('is-used') && t.dataset.key === want
        t.classList.toggle('is-hint', on)
        if (on) shown = true
      }
    }

    function put(tile: HTMLButtonElement): void {
      const key = tile.dataset.key ?? ''
      alive = alive.filter((s) => s.keys[placed] === key)
      const shownAs = alive[0]?.words[placed] ?? key
      tile.classList.add('is-used')
      tile.classList.remove('is-hint')
      tile.disabled = true
      slots.append(el('span', 'pr-word', shownAs))
      line.classList.remove('is-empty')
      placed++
      const complete = alive.find((s) => s.keys.length === placed)
      if (complete) {
        solved(complete)
        return
      }
      if (errors >= 2) hintNext()
    }

    function solved(answer: Sentence): void {
      done = true
      card.classList.add('is-solved')
      help.hidden = true
      pool.hidden = true
      onSolved(errors)
      // Звучит основной вариант: его и озвучиваем.
      const src = theoryAudioSrc(lessonNumber, p.phrase.es)
      const sentence = el('span', 'pr-es', sentenceText(answer))
      sentence.lang = 'es'
      let say: HTMLElement = sentence
      if (src) {
        const b = button('pr-say', sentence, el('span', 'th-say-icon', icon('sound')))
        b.addEventListener('click', () => playTheoryAudio(src, b))
        say = b
        playTheoryAudio(src, b)
      } else {
        playUiSound('know')
      }
      const nextBtn = button('pr-next', 'Дальше →')
      nextBtn.addEventListener('click', () => {
        stopTheoryAudio()
        playUiSound('tap')
        onNext()
      })
      const parts: HTMLElement[] = [
        el('p', 'pr-verdict', errors === 0 ? '✓ Верно!' : `✓ Собрано · ${errors} ${plural(errors, 'ошибка', 'ошибки', 'ошибок')}`),
        say,
      ]
      if (answer !== main) {
        const also = el('span', '', sentenceText(main))
        also.lang = 'es'
        // Вариант, выведенный по правилам (без «yo», другой порядок слов), ничем не хуже основного.
        parts.push(el('p', 'pr-also', answer.auto ? 'Ещё можно: ' : 'Чаще говорят: ', also))
      }
      parts.push(nextBtn)
      after.replaceChildren(...parts)
      after.hidden = false
      card.append(after)
      nextBtn.focus({ preventScroll: true })
    }

    for (const key of shuffle(p.tiles)) {
      const tile = button('pr-tile', key)
      tile.dataset.key = key
      tile.addEventListener('click', () => {
        if (done || tile.classList.contains('is-used')) return
        if (fits(key)) {
          put(tile)
          return
        }
        errors++
        const want = expected()
        if (want) {
          recordConfusion(stats, want, key)
          saveStats(lessonNumber, stats)
        }
        playUiSound('learn')
        tile.classList.add('is-wrong')
        shake(tile)
        window.setTimeout(() => tile.classList.remove('is-wrong'), 600)
        if (errors >= 2) hintNext()
      })
      tiles.push(tile)
      pool.append(tile)
    }

    help.addEventListener('click', () => {
      if (done) return
      const want = expected()
      const tile = tiles.find((t) => !t.classList.contains('is-used') && t.dataset.key === want)
      if (!tile) return
      errors++
      put(tile)
    })

    return card
  }

  /* ---------- Итог ---------- */

  function showResult(run: Run, again: (() => void) | null, focusLabel?: string): void {
    playUiSound('complete')
    view.classList.remove('is-round')
    const size = run.size
    const clean = cleanOf(run)
    const mistakes = Object.entries(run.first)
      .filter(([, n]) => n > 0)
      .map(([key, n]) => ({ p: byKey.get(key), n }))
      .filter((m): m is { p: ParsedPhrase; n: number } => !!m.p)
      .sort((a, b) => b.n - a.n)
    const box = el(
      'div',
      'pr-result',
      el('p', 'th-kicker', focusLabel ? `Тренировка: ${focusLabel}` : `Урок ${lessonNumber} · практика`),
      el('p', 'pr-score', el('b', '', `${clean} из ${size}`), ' без ошибок'),
      el(
        'p',
        'pr-score-sub',
        clean === size ? 'Отлично! Все фразы собраны с первого раза.' : 'Здесь были ошибки — посмотри ещё раз:'
      )
    )
    if (mistakes.length) {
      box.append(
        el(
          'ul',
          'pr-mistakes',
          ...mistakes.map(({ p, n }) => {
            const es = el('span', 'pr-mist-es', sentenceText(p.answers[0]!))
            es.lang = 'es'
            return el(
              'li',
              'pr-mist',
              el('span', 'pr-mist-ru', p.phrase.ru, p.phrase.hint ? el('small', '', ` (${p.phrase.hint})`) : ''),
              es,
              el('span', 'pr-mist-n', `${n} ${plural(n, 'ошибка', 'ошибки', 'ошибок')}`)
            )
          })
        )
      )
    }
    if (again) {
      const b = button('pr-start', `Следующие ${portion} ${phrasesWord(portion)}`)
      b.addEventListener('click', again)
      box.append(b)
    }
    const statsBtn = button('pr-secondary', icon('chart'), ' Разбор ошибок')
    statsBtn.addEventListener('click', () => showStats())
    const done = button('pr-secondary', 'Готово')
    done.addEventListener('click', () => {
      playUiSound('tap')
      showIntro()
    })
    box.append(statsBtn, done)
    view.replaceChildren(box)
    view.scrollTop = 0
  }

  showIntro()
}
