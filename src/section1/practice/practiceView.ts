import type { LessonPractice } from './types'
import { parsePractice, practiceSignature, shuffle, type ParsedPhrase, type Sentence } from './phrases'
import {
  GROUP_TITLE,
  analyze,
  focusPhrases,
  loadStats,
  phraseKind,
  recordAttempt,
  recordConfusion,
  saveStats,
  shakyPhrases,
  type Analysis,
  type Group,
  type StatItem,
} from './stats'
import { playTheoryAudio, stopTheoryAudio, theoryAudioSrc } from '../theory/theoryAudio'
import { playUiSound } from '../../settings/uiSounds'

/*
 * Практика урока, как в «Полиглоте»: по-русски фраза — по-испански собираешь её из слов,
 * по одному слову: верное встаёт в строку, неверное трясётся и считается ошибкой.
 * Все 100 фраз урока за один проход, в случайном порядке; фразу с ошибкой спросим ещё раз
 * через несколько фраз. Можно выйти в любой момент — прогресс сохраняется.
 * Каждая ошибка идёт в «Разбор ошибок»: где слабые места (темы, лица, глаголы) и
 * тренировка только по ним.
 */

export type PracticeViewOptions = {
  lessonNumber: number
  practice: LessonPractice
  /** Открыть правило в теории: id раздела. */
  onTheory?: (sectionId: string) => void
}

const STORAGE_KEY = 'mnemonic-practice-v2'
const FOCUS_KEY = 'mnemonic-practice-focus-v1'
/** Через сколько фраз вернуть фразу с ошибкой. */
const RETRY_GAP = 5
/** Сколько фраз в тренировке слабых мест. */
const FOCUS_LIMIT = 40

/** Проход по фразам: порядок, где сейчас, ошибки с первого раза, что уже вернули на повтор. */
type Run = {
  queue: number[]
  pos: number
  first: Record<string, number>
  retried: number[]
}

type MainSession = Run & {
  sig: string
  /** Итог прошлого полного прохода и лучший: сколько без ошибок. */
  last?: number
  best?: number
}

type FocusRun = Run & { sig: string; label: string; size: number }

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
}

function validRun(r: Partial<Run> | undefined, total: number): r is Run {
  return (
    !!r &&
    Array.isArray(r.queue) &&
    r.queue.every((i) => Number.isInteger(i) && i >= 0 && i < total) &&
    Number.isInteger(r.pos) &&
    typeof r.first === 'object' &&
    r.first !== null
  )
}

function newRun(ids: number[]): Run {
  return { queue: shuffle(ids), pos: 0, first: {}, retried: [] }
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

/** «фраза», «фразы», «фраз». */
function plural(n: number, one: string, few: string, many: string): string {
  const d = n % 10
  const dd = n % 100
  if (d === 1 && dd !== 11) return one
  if (d >= 2 && d <= 4 && (dd < 12 || dd > 14)) return few
  return many
}

const phrasesWord = (n: number): string => plural(n, 'фраза', 'фразы', 'фраз')

const KIND_LABEL = { yes: '✅ Утверждение', no: '❌ Отрицание', q: '❓ Вопрос', cmd: '❗ Команда' } as const

function sentenceText(s: Sentence): string {
  return `${s.open}${s.words.join(' ')}${s.close}`
}

export function createPracticeView({ lessonNumber, practice, onTheory }: PracticeViewOptions): HTMLElement {
  const view = el('div', 'pr-view')
  view.setAttribute('role', 'tabpanel')
  view.setAttribute('aria-label', 'Практика урока')

  const phrases = parsePractice(practice)
  const total = phrases.length
  const allIds = phrases.map((p) => p.index)
  const sig = practiceSignature(practice)
  const stats = loadStats(lessonNumber, sig)

  let session = loadMain()
  let focus = loadFocus()

  function loadMain(): MainSession {
    const s = loadMap<MainSession>(STORAGE_KEY)[lessonNumber]
    if (s && s.sig === sig && validRun(s, total)) return { ...s, retried: s.retried ?? [] }
    return { sig, ...newRun(allIds), last: s?.sig === sig ? s.last : undefined, best: s?.sig === sig ? s.best : undefined }
  }

  function loadFocus(): FocusRun | null {
    const f = loadMap<FocusRun>(FOCUS_KEY)[lessonNumber]
    if (f && f.sig === sig && validRun(f, total) && f.pos < f.queue.length) return { ...f, retried: f.retried ?? [] }
    return null
  }

  const saveMain = (): void => saveIn(STORAGE_KEY, lessonNumber, session)
  const saveFocus = (): void => saveIn(FOCUS_KEY, lessonNumber, focus)

  const doneOf = (run: Run): number => Object.keys(run.first).length
  const cleanOf = (run: Run): number => Object.values(run.first).filter((n) => n === 0).length
  const mainFinished = (): boolean => doneOf(session) >= total && session.pos >= session.queue.length

  function restartMain(): void {
    session = { sig, ...newRun(allIds), last: session.last, best: session.best }
    saveMain()
  }

  /** Тренировка: фразы спрашиваем в том порядке, в каком их дали (сначала — с ошибками). */
  function startFocus(ids: number[], label: string): void {
    if (!ids.length) return
    focus = { sig, label, size: ids.length, queue: [...ids], pos: 0, first: {}, retried: [] }
    saveFocus()
    play('focus')
  }

  /* ---------- Начало ---------- */

  function showIntro(): void {
    stopTheoryAudio()
    const done = doneOf(session)
    const finished = mainFinished()
    const box = el(
      'div',
      'pr-intro',
      el('p', 'th-kicker', `Урок ${lessonNumber} · практика`),
      el('h2', 'th-title', 'Собери фразу'),
      el(
        'p',
        'pr-lead',
        `${total} ${phrasesWord(total)} урока. Переводи с русского на испанский: нажимай на слова по порядку. ` +
          'Среди слов есть лишние. Фразу с ошибкой спросим ещё раз чуть позже.'
      )
    )

    const fill = el('span', 'pr-progress-fill')
    fill.style.width = `${finished ? 100 : (done / Math.max(1, total)) * 100}%`
    const progress = el(
      'div',
      'pr-progress',
      el(
        'p',
        'pr-progress-text',
        el('b', '', finished ? 'Пройдено' : `${done} из ${total}`),
        finished ? ` · без ошибок ${cleanOf(session)} из ${total}` : done ? ` · без ошибок ${cleanOf(session)}` : ' · ещё не начато'
      ),
      el('span', 'pr-progress-bar', fill)
    )
    if (session.best !== undefined && !(finished && session.best === cleanOf(session))) {
      progress.append(el('p', 'pr-progress-best', `Лучший проход: ${session.best} из ${total} без ошибок`))
    }
    box.append(progress)

    if (finished || done === 0) {
      const start = button('pr-start', finished ? 'Пройти ещё раз' : `Начать: ${total} ${phrasesWord(total)}`)
      start.addEventListener('click', () => {
        if (finished) restartMain()
        play('main')
      })
      box.append(start)
    } else {
      const resume = button('pr-start', `Продолжить · ${done + 1}-я фраза`)
      resume.addEventListener('click', () => play('main'))
      const restart = button('pr-secondary', 'Начать заново')
      restart.addEventListener('click', () => {
        restartMain()
        play('main')
      })
      box.append(resume, restart)
    }

    box.append(statsCard())
    box.append(el('p', 'pr-foot', 'Можно выйти в любой момент — продолжишь с того же места.'))
    view.replaceChildren(box)
    view.scrollTop = 0
  }

  /** Карточка «Разбор ошибок» на первом экране: слабые места и кнопка тренировки. */
  function statsCard(): HTMLElement {
    const a = analyze(phrases, practice, stats)
    const card = el('div', 'pr-stats-card', el('p', 'pr-stats-title', '📊 Разбор ошибок'))
    if (focus) {
      const left = doneOf(focus)
      const go = button('pr-focus-btn', `🎯 Продолжить: ${focus.label} · ${left} из ${focus.size}`)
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
        el('div', 'pr-weak-chips', ...a.weak.slice(0, 4).map((it) => el('span', 'pr-weak-chip', it.title, el('b', '', ` ${Math.round(it.rate * 100)}%`))))
      )
    } else {
      card.append(
        el('p', 'pr-stats-sub', a.shaky ? `Ошибки пока редкие: ${a.shaky} ${phrasesWord(a.shaky)} с ошибкой.` : 'Слабых мест нет — так держать!')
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
    const ids = a.weak.length ? focusPhrases(a.weak, stats, FOCUS_LIMIT) : shuffle(shakyPhrases(phrases, stats)).slice(0, FOCUS_LIMIT)
    if (!ids.length) return null
    const label = a.weak.length ? 'слабые места' : 'фразы с ошибками'
    const text = a.weak.length ? '🎯 Тренировать' : '🎯 Повторить ошибки'
    const b = button('pr-start pr-train', `${text} · ${ids.length} ${phrasesWord(ids.length)}`)
    b.addEventListener('click', () => startFocus(ids, label))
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
      el('p', 'pr-stat-meta', `ошибок ${it.errs} из ${it.tries} ${plural(it.tries, 'попытки', 'попыток', 'попыток')} · ${it.phrases.length} ${phrasesWord(it.phrases.length)} в уроке`)
    )
    if (!withActions) return row
    const actions = el('div', 'pr-stat-actions')
    const train = button('pr-mini', '🎯 Тренировать')
    train.addEventListener('click', () => startFocus(focusPhrases([it], stats, FOCUS_LIMIT), it.title))
    actions.append(train)
    if (it.section && onTheory) {
      const section = it.section
      const rule = button('pr-mini', '📖 Правило')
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
      el('h2', 'th-title', '📊 Разбор ошибок')
    )
    if (!a.tried) {
      box.append(el('p', 'pr-lead', 'Пока пусто: реши несколько фраз — и здесь будет видно, какие темы, лица и глаголы даются труднее.'), back)
      view.replaceChildren(box)
      view.scrollTop = 0
      return
    }
    box.append(
      el(
        'p',
        'pr-lead',
        `Решал ${a.tried} из ${total} ${phrasesWord(total)}. Сейчас с ошибкой: ${a.shaky}. ` +
          'Считаются последние 4 попытки каждой фразы: исправишься — тема уйдёт из слабых.'
      )
    )

    box.append(el('h3', 'pr-stats-h', '⚠️ Слабые места'))
    if (a.weak.length) box.append(...a.weak.map((it) => statRow(it, true)))
    else box.append(el('p', 'pr-stats-empty', 'Нет: ни в одной теме ошибок не больше, чем в каждой четвёртой попытке.'))
    const train = trainButton(a)
    if (train) box.append(train)

    if (a.confusions.length) {
      box.append(
        el('h3', 'pr-stats-h', '🔀 Частые путаницы'),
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

  /* ---------- Проход ---------- */

  function play(mode: 'main' | 'focus'): void {
    const run: Run | null = mode === 'main' ? session : focus
    if (!run) return
    playUiSound('tap')
    const size = mode === 'main' ? total : (focus?.size ?? run.queue.length)
    const save = mode === 'main' ? saveMain : saveFocus

    const count = el('span', 'pr-count')
    const bar = el('span', 'pr-bar-fill')
    const quit = button('pr-quit', '✕')
    quit.setAttribute('aria-label', 'Выйти: прогресс сохранится')
    quit.addEventListener('click', () => {
      playUiSound('tap')
      showIntro()
    })
    const top = el('div', 'pr-top', count, el('span', 'pr-bar', bar), quit)
    const stage = el('div', 'pr-stage')
    const round = el('div', 'pr-round')
    if (mode === 'focus' && focus) round.append(el('p', 'pr-focus-label', `🎯 Тренировка: ${focus.label}`))
    round.append(top, stage)
    view.replaceChildren(round)

    const syncTop = (): void => {
      const done = doneOf(run)
      const retry = run.first[String(run.queue[run.pos])] !== undefined
      count.textContent = `${Math.min(size, retry ? done : done + 1)} / ${size}`
      bar.style.width = `${(done / Math.max(1, size)) * 100}%`
    }

    function next(): void {
      if (run!.pos >= run!.queue.length) {
        finish()
        return
      }
      const index = run!.queue[run!.pos]!
      const phrase = phrases[index]
      if (!phrase) {
        run!.pos++
        next()
        return
      }
      const retry = run!.first[String(index)] !== undefined
      syncTop()
      stage.replaceChildren(
        phraseCard(
          phrase,
          retry,
          (errors) => {
            const key = String(index)
            if (run!.first[key] === undefined) {
              run!.first[key] = errors
              if (errors > 0 && !run!.retried.includes(index)) {
                run!.retried.push(index)
                run!.queue.splice(Math.min(run!.queue.length, run!.pos + 1 + RETRY_GAP), 0, index)
              }
            }
            run!.pos++
            if (mode === 'main' && run!.pos >= run!.queue.length) {
              const clean = cleanOf(run!)
              session.last = clean
              session.best = Math.max(session.best ?? 0, clean)
            }
            save()
            recordAttempt(stats, index, errors)
            saveStats(lessonNumber, stats)
            bar.style.width = `${(doneOf(run!) / Math.max(1, size)) * 100}%`
          },
          () => next()
        )
      )
      view.scrollTop = 0
    }

    function finish(): void {
      if (mode === 'main') {
        showResult(session, `${total}`, () => {
          restartMain()
          play('main')
        })
        return
      }
      const done = focus
      focus = null
      saveFocus()
      if (done) showResult(done, `${done.size}`, null, done.label)
      else showIntro()
    }

    next()
  }

  /** Одна фраза: русский текст, строка ответа и слова. onSolved — собрана, onNext — «Дальше». */
  function phraseCard(p: ParsedPhrase, retry: boolean, onSolved: (errors: number) => void, onNext: () => void): HTMLElement {
    const main = p.answers[0]!
    const card = el('div', 'pr-card')
    const kind = el('p', 'pr-kind', KIND_LABEL[phraseKind(main)])
    if (retry) kind.append(el('span', 'pr-retry', '🔁 ещё раз'))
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
    const help = button('pr-help', '💡 Подсказать слово')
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
        const b = button('pr-say', sentence, el('span', 'th-say-icon', '🔊'))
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
        parts.push(el('p', 'pr-also', 'Чаще говорят: ', also))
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

  function showResult(run: Run, of: string, again: (() => void) | null, focusLabel?: string): void {
    playUiSound('complete')
    const size = Number(of)
    const clean = cleanOf(run)
    const mistakes = Object.entries(run.first)
      .filter(([, n]) => n > 0)
      .map(([i, n]) => ({ p: phrases[Number(i)], n }))
      .filter((m): m is { p: ParsedPhrase; n: number } => !!m.p)
      .sort((a, b) => b.n - a.n)
    const box = el(
      'div',
      'pr-result',
      el('p', 'th-kicker', focusLabel ? `🎯 Тренировка: ${focusLabel}` : `Урок ${lessonNumber} · практика`),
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
      const b = button('pr-start', 'Пройти ещё раз')
      b.addEventListener('click', again)
      box.append(b)
    }
    const statsBtn = button('pr-secondary', '📊 Разбор ошибок')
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
  return view
}
