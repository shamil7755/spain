import type { LessonPractice, Phrase, PhraseKind } from './types'
import { allPhrases, distractors, pickRound, shuffle } from './generate'
import { playTheoryAudio, stopTheoryAudio, theoryAudioSrc } from '../theory/theoryAudio'
import { playUiSound } from '../../settings/uiSounds'

/*
 * Практика урока, как в «Полиглоте»: по-русски фраза — по-испански собираешь её из слов,
 * по одному слову: верное встаёт в строку, неверное трясётся и считается ошибкой.
 * Подход — 10 фраз, в конце — сколько без ошибок и где ошибся. Звук — если у фразы есть запись.
 */

export type PracticeViewOptions = {
  lessonNumber: number
  practice: LessonPractice
}

const ROUND = 10
const STORAGE_KEY = 'mnemonic-practice-v1'

const KINDS: { kind: PhraseKind; mark: string; label: string }[] = [
  { kind: 'yes', mark: '✅', label: 'Утверждение' },
  { kind: 'no', mark: '❌', label: 'Отрицание' },
  { kind: 'q', mark: '❓', label: 'Вопрос' },
]

type Stored = { solved: number; clean: number; kinds: PhraseKind[] }

function load(lessonNumber: number): Stored {
  const empty: Stored = { solved: 0, clean: 0, kinds: ['yes', 'no', 'q'] }
  try {
    const all = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}') as Record<string, Partial<Stored>>
    const mine = all[lessonNumber] ?? {}
    const kinds = (mine.kinds ?? []).filter((k) => KINDS.some((x) => x.kind === k))
    return {
      solved: Number(mine.solved) || 0,
      clean: Number(mine.clean) || 0,
      kinds: kinds.length ? kinds : empty.kinds,
    }
  } catch {
    return empty
  }
}

function save(lessonNumber: number, data: Stored): void {
  try {
    const all = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}') as Record<string, Stored>
    all[lessonNumber] = data
    localStorage.setItem(STORAGE_KEY, JSON.stringify(all))
  } catch {
    /* ignore */
  }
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

export function createPracticeView({ lessonNumber, practice }: PracticeViewOptions): HTMLElement {
  const view = el('div', 'pr-view')
  view.setAttribute('role', 'tabpanel')
  view.setAttribute('aria-label', 'Практика урока')

  const phrases = allPhrases(practice)
  const seen = new Set<string>()
  const stored = load(lessonNumber)

  /* ---------- Начало: что тренировать ---------- */

  function showIntro(): void {
    stopTheoryAudio()
    const statSolved = el('b', '', String(stored.solved))
    const stats = el(
      'div',
      'pr-stats',
      el('span', 'pr-stat', el('b', '', String(phrases.length)), plural(phrases.length, 'фраза', 'фразы', 'фраз')),
      el('span', 'pr-stat', el('b', '', String(practice.verbs.length)), plural(practice.verbs.length, 'глагол', 'глагола', 'глаголов')),
      el('span', 'pr-stat', statSolved, 'решено')
    )
    const kinds = el('div', 'pr-kinds')
    kinds.setAttribute('role', 'group')
    kinds.setAttribute('aria-label', 'Что тренировать')
    for (const k of KINDS) {
      const b = button('pr-kind-toggle', el('span', 'pr-kind-mark', k.mark), k.label)
      const sync = (): void => {
        const on = stored.kinds.includes(k.kind)
        b.classList.toggle('is-on', on)
        b.setAttribute('aria-pressed', String(on))
      }
      b.addEventListener('click', () => {
        const on = stored.kinds.includes(k.kind)
        if (on && stored.kinds.length === 1) {
          shake(b)
          return
        }
        stored.kinds = on ? stored.kinds.filter((x) => x !== k.kind) : [...stored.kinds, k.kind]
        stored.kinds = KINDS.map((x) => x.kind).filter((x) => stored.kinds.includes(x))
        save(lessonNumber, stored)
        playUiSound('tap')
        sync()
      })
      sync()
      kinds.append(b)
    }
    const start = button('pr-start', `Начать: ${ROUND} фраз`)
    start.addEventListener('click', () => startRound())
    view.replaceChildren(
      el(
        'div',
        'pr-intro',
        el('p', 'th-kicker', `Урок ${lessonNumber} · практика`),
        el('h2', 'th-title', 'Собери фразу'),
        el(
          'p',
          'pr-lead',
          'Переводи с русского на испанский: нажимай на слова по порядку. Среди них есть лишние — это ловушки.'
        ),
        stats,
        el('p', 'pr-label', 'Что тренировать'),
        kinds,
        start
      )
    )
  }

  /* ---------- Подход: 10 фраз ---------- */

  function startRound(): void {
    playUiSound('tap')
    const round = pickRound(phrases, ROUND, stored.kinds, seen)
    const mistakes: { phrase: Phrase; count: number }[] = []
    let index = 0

    const count = el('span', 'pr-count')
    const bar = el('span', 'pr-bar-fill')
    const quit = button('pr-quit', '✕')
    quit.setAttribute('aria-label', 'Закончить подход')
    quit.addEventListener('click', () => {
      playUiSound('tap')
      showIntro()
    })
    const stage = el('div', 'pr-stage')
    view.replaceChildren(el('div', 'pr-round', el('div', 'pr-top', count, el('span', 'pr-bar', bar), quit), stage))

    function next(): void {
      if (index >= round.length) {
        showResult(round.length, mistakes)
        return
      }
      const phrase = round[index]!
      count.textContent = `${index + 1} / ${round.length}`
      bar.style.width = `${(index / round.length) * 100}%`
      stage.replaceChildren(
        phraseCard(phrase, (errors) => {
          stored.solved++
          if (errors === 0) stored.clean++
          else mistakes.push({ phrase, count: errors })
          save(lessonNumber, stored)
          bar.style.width = `${((index + 1) / round.length) * 100}%`
        }, () => {
          index++
          next()
        })
      )
      view.scrollTop = 0
    }
    next()
  }

  /** Одна фраза: русский текст, строка ответа и слова. onSolved — собрана, onNext — «Дальше». */
  function phraseCard(phrase: Phrase, onSolved: (errors: number) => void, onNext: () => void): HTMLElement {
    const kind = KINDS.find((k) => k.kind === phrase.kind)!
    const card = el('div', 'pr-card')
    card.append(el('p', 'pr-kind', `${kind.mark} ${kind.label}`), el('p', 'pr-ru', phrase.ru))
    if (phrase.hint) card.append(el('p', 'pr-hint', phrase.hint))

    const q = phrase.kind === 'q'
    const slots = el('span', 'pr-slots')
    const line = el('div', 'pr-line is-empty')
    line.lang = 'es'
    if (q) line.append(el('span', 'pr-mark', '¿'))
    line.append(
      el('span', 'pr-placeholder', 'нажимай на слова по порядку'),
      slots,
      el('span', q ? 'pr-mark' : 'pr-mark pr-dot', q ? '?' : '.')
    )
    line.querySelector('.pr-placeholder')?.setAttribute('lang', 'ru')

    const pool = el('div', 'pr-pool')
    pool.lang = 'es'
    const help = button('pr-help', '💡 Подсказать слово')
    const after = el('div', 'pr-after')
    after.hidden = true
    card.append(line, pool, el('div', 'pr-actions', help))

    let placed = 0
    let errors = 0
    const tiles: HTMLButtonElement[] = []

    function expected(): string | undefined {
      return phrase.words[placed]
    }

    function hintNext(): void {
      const want = expected()
      for (const t of tiles) t.classList.toggle('is-hint', !t.classList.contains('is-used') && t.textContent === want)
    }

    function put(tile: HTMLButtonElement): void {
      tile.classList.add('is-used')
      tile.classList.remove('is-hint')
      tile.disabled = true
      slots.append(el('span', 'pr-word', tile.textContent ?? ''))
      line.classList.remove('is-empty')
      placed++
      if (errors >= 2 && placed < phrase.words.length) hintNext()
      if (placed >= phrase.words.length) solved()
    }

    function solved(): void {
      card.classList.add('is-solved')
      help.hidden = true
      pool.hidden = true
      onSolved(errors)
      const src = theoryAudioSrc(lessonNumber, phrase.es)
      const sentence = el('span', 'pr-es', phrase.es)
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
      after.replaceChildren(
        el('p', 'pr-verdict', errors === 0 ? '✓ Верно!' : `✓ Собрано · ${errors} ${plural(errors, 'ошибка', 'ошибки', 'ошибок')}`),
        say,
        nextBtn
      )
      after.hidden = false
      card.append(after)
      nextBtn.focus({ preventScroll: true })
    }

    for (const word of shuffle([...phrase.words, ...distractors(practice, phrase)])) {
      const tile = button('pr-tile', word)
      tile.addEventListener('click', () => {
        if (card.classList.contains('is-solved') || tile.classList.contains('is-used')) return
        if (word === expected()) {
          put(tile)
          return
        }
        errors++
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
      const want = expected()
      const tile = tiles.find((t) => !t.classList.contains('is-used') && t.textContent === want)
      if (!tile) return
      errors++
      put(tile)
    })

    return card
  }

  /* ---------- Итог подхода ---------- */

  function showResult(total: number, mistakes: { phrase: Phrase; count: number }[]): void {
    playUiSound('complete')
    const clean = total - mistakes.length
    const box = el(
      'div',
      'pr-result',
      el('p', 'th-kicker', `Урок ${lessonNumber} · практика`),
      el('p', 'pr-score', el('b', '', `${clean} из ${total}`), ' без ошибок'),
      el('p', 'pr-score-sub', clean === total ? 'Отлично! Все фразы собраны с первого раза.' : 'Вот где были ошибки — посмотри ещё раз:')
    )
    if (mistakes.length) {
      box.append(
        el(
          'ul',
          'pr-mistakes',
          ...mistakes.map(({ phrase, count }) => {
            const es = el('span', 'pr-mist-es', phrase.es)
            es.lang = 'es'
            return el(
              'li',
              'pr-mist',
              el('span', 'pr-mist-ru', phrase.ru, phrase.hint ? el('small', '', ` (${phrase.hint})`) : ''),
              es,
              el('span', 'pr-mist-n', `${count} ${plural(count, 'ошибка', 'ошибки', 'ошибок')}`)
            )
          })
        )
      )
    }
    const again = button('pr-start', `Ещё ${ROUND} фраз`)
    again.addEventListener('click', () => startRound())
    const done = button('pr-secondary', 'Готово')
    done.addEventListener('click', () => {
      playUiSound('tap')
      showIntro()
    })
    box.append(again, done)
    view.replaceChildren(box)
    view.scrollTop = 0
  }

  showIntro()
  return view
}
