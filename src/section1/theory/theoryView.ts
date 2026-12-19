import type { CheckItem, Example, LessonTheory, Rich, TheoryBlock, TheorySection, Tile } from './types'
import { playTheoryAudio, theoryAudioSrc } from './theoryAudio'

export type TheoryViewOptions = {
  theory: LessonTheory
  /** Кнопка в конце: перейти к словам урока. */
  onWords: () => void
}

type Ctx = {
  lessonNumber: number
  /** Блок «проверь себя» решён целиком. */
  onCheckDone: (sectionId: string) => void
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

const MARKUP = /(\*\*|==|__)(.+?)\1/g

/** Разметка **жирный**, ==выделение==, __ударная буква__ → узлы (без innerHTML). */
function rich(text: Rich): DocumentFragment {
  const frag = document.createDocumentFragment()
  let last = 0
  for (const m of text.matchAll(MARKUP)) {
    const at = m.index ?? 0
    if (at > last) frag.append(text.slice(last, at))
    const node =
      m[1] === '**' ? el('b') : el('span', m[1] === '==' ? 'th-hl' : 'th-stress')
    node.append(rich(m[2] ?? ''))
    frag.append(node)
    last = at + m[0].length
  }
  if (last < text.length) frag.append(text.slice(last))
  return frag
}

function plain(text: Rich): string {
  return text.replace(/\*\*|==|__/g, '')
}

function shuffle<T>(items: T[]): T[] {
  const a = [...items]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[a[i], a[j]] = [a[j]!, a[i]!]
  }
  return a
}

function sayIt(ctx: Ctx, say: string | undefined): void {
  if (!say) return
  const src = theoryAudioSrc(ctx.lessonNumber, say)
  if (src) playTheoryAudio(src)
}

/** Испанский текст: если есть запись — кнопка со 🔊, иначе просто текст. */
function spoken(ctx: Ctx, say: string | null | undefined, content: Node, extraClass = ''): HTMLElement {
  const src = say ? theoryAudioSrc(ctx.lessonNumber, say) : undefined
  if (!src) {
    const s = el('span', `th-es ${extraClass}`.trim(), content)
    s.lang = 'es'
    return s
  }
  const icon = el('span', 'th-say-icon', '🔊')
  icon.setAttribute('aria-hidden', 'true')
  // Текст — одним куском: внутри flex-кнопки выделенные буквы иначе отрываются («gra c ias»).
  const b = button(`th-es th-say ${extraClass}`.trim(), el('span', 'th-say-text', content), icon)
  b.lang = 'es'
  b.addEventListener('click', () => playTheoryAudio(src, b))
  return b
}

function exampleSay(ex: Example): string | null {
  return ex.say === false ? null : (ex.say ?? plain(ex.es))
}

function exampleRow(ctx: Ctx, ex: Example): HTMLElement {
  const row = el('div', 'th-ex', spoken(ctx, exampleSay(ex), rich(ex.es)))
  if (ex.ru) row.append(el('span', 'th-ex-ru', rich(ex.ru)))
  return row
}

function examplesList(ctx: Ctx, items: Example[]): HTMLElement {
  return el('div', 'th-examples', ...items.map((ex) => exampleRow(ctx, ex)))
}

const TILE_CAPTION: Record<NonNullable<Tile['role']>, string> = {
  who: 'кто',
  neg: 'не',
  verb: 'делает',
  mark: '',
}

function formula(tiles: Tile[]): HTMLElement {
  const row = el('div', 'th-formula')
  row.lang = 'es'
  for (const tile of tiles) {
    const role = tile.role ?? 'verb'
    if (role === 'mark') {
      row.append(el('span', 'th-fmark', tile.t))
      continue
    }
    const cell = el('span', 'th-fcell', el('span', `th-ftile th-ftile--${role}`, tile.t))
    const caption = el('span', 'th-fcap', TILE_CAPTION[role])
    caption.lang = 'ru'
    cell.append(caption)
    row.append(cell)
  }
  return row
}

/* ---------- «Проверь себя» ---------- */

function shake(node: HTMLElement): void {
  node.classList.remove('is-shake')
  void node.offsetWidth // перезапуск анимации
  node.classList.add('is-shake')
}

function explainLine(text: Rich | undefined): HTMLElement | null {
  if (!text) return null
  const p = el('p', 'th-q-explain', rich(text))
  p.hidden = true
  return p
}

function choiceItem(ctx: Ctx, item: Extract<CheckItem, { kind: 'choice' }>, done: () => void): HTMLElement {
  const box = el('div', 'th-q', el('p', 'th-q-text', rich(item.q)))
  const options = el('div', 'th-q-options')
  const explain = explainLine(item.explain)
  item.options.forEach((text, i) => {
    const b = button('th-opt', text)
    b.addEventListener('click', () => {
      if (box.classList.contains('is-solved')) return
      if (i !== item.answer) {
        b.classList.add('is-wrong')
        b.disabled = true
        shake(b)
        return
      }
      b.classList.add('is-right')
      box.classList.add('is-solved')
      for (const other of options.querySelectorAll('button')) other.disabled = true
      if (explain) explain.hidden = false
      sayIt(ctx, item.say)
      done()
    })
    options.append(b)
  })
  box.append(options)
  if (explain) box.append(explain)
  return box
}

function stressItem(ctx: Ctx, item: Extract<CheckItem, { kind: 'stress' }>, done: () => void): HTMLElement {
  const syllables = el('div', 'th-syllables')
  syllables.lang = 'es'
  const box = el('div', 'th-q th-q--stress')
  const explain = explainLine(item.explain)
  item.word.split('·').forEach((part, i) => {
    if (i > 0) syllables.append(el('span', 'th-syl-dot', '·'))
    const b = button('th-syl', part)
    b.addEventListener('click', () => {
      if (box.classList.contains('is-solved')) return
      if (i !== item.answer) {
        b.classList.add('is-wrong')
        shake(b)
        window.setTimeout(() => b.classList.remove('is-wrong'), 700)
        return
      }
      b.classList.add('is-right')
      box.classList.add('is-solved')
      if (explain) explain.hidden = false
      sayIt(ctx, item.say)
      done()
    })
    syllables.append(b)
  })
  const row = el('div', 'th-q-row', syllables)
  if (item.ru) row.append(el('span', 'th-q-ru', item.ru))
  box.append(row)
  if (explain) box.append(explain)
  return box
}

function endingItem(ctx: Ctx, item: Extract<CheckItem, { kind: 'ending' }>, done: () => void): HTMLElement {
  const slot = el('span', 'th-ending-slot', '?')
  const word = el('span', 'th-ending-word', item.stem, slot)
  const line = el('p', 'th-ending-line', el('span', 'th-ending-who', item.who), word)
  line.lang = 'es'
  if (item.ru) line.append(el('span', 'th-q-ru', rich(item.ru)))
  const box = el('div', 'th-q', line)
  const options = el('div', 'th-q-options')
  const explain = explainLine(item.explain)
  item.options.forEach((end, i) => {
    const b = button('th-opt th-opt--es', `-${end}`)
    b.lang = 'es'
    b.addEventListener('click', () => {
      if (box.classList.contains('is-solved')) return
      if (i !== item.answer) {
        b.classList.add('is-wrong')
        b.disabled = true
        shake(b)
        return
      }
      slot.textContent = end
      slot.classList.add('is-filled')
      b.classList.add('is-right')
      box.classList.add('is-solved')
      for (const other of options.querySelectorAll('button')) other.disabled = true
      if (explain) explain.hidden = false
      sayIt(ctx, item.say)
      done()
    })
    options.append(b)
  })
  box.append(options)
  if (explain) box.append(explain)
  return box
}

function buildItem(ctx: Ctx, item: Extract<CheckItem, { kind: 'build' }>, done: () => void): HTMLElement {
  const box = el('div', 'th-q th-build', el('p', 'th-build-ru', item.ru))
  const slots = el('span', 'th-build-slots')
  const line = el('div', 'th-build-line is-empty')
  line.lang = 'es'
  const placeholder = el('span', 'th-build-placeholder', 'нажимай на слова по порядку')
  placeholder.lang = 'ru'
  if (item.question) line.append(el('span', 'th-build-mark', '¿'))
  line.append(placeholder, slots, el('span', item.question ? 'th-build-mark' : 'th-build-mark th-build-dot', item.question ? '?' : '.'))
  const syncEmpty = (): void => {
    line.classList.toggle('is-empty', slots.childElementCount === 0)
  }
  const pool = el('div', 'th-build-pool')
  pool.lang = 'es'
  const answerText = `${item.question ? '¿' : ''}${item.answer.join(' ')}${item.question ? '?' : '.'}`
  const hint = el('p', 'th-q-hint', 'Ответ: ', el('b', '', answerText))
  hint.hidden = true
  let misses = 0
  const placed: { from: HTMLButtonElement; copy: HTMLButtonElement }[] = []
  const locked = (): boolean => box.classList.contains('is-solved') || box.classList.contains('is-wrong')

  function verify(): void {
    const got = placed.map((p) => p.copy.textContent ?? '')
    if (got.join(' ') === item.answer.join(' ')) {
      box.classList.add('is-solved')
      hint.hidden = true
      sayIt(ctx, item.say)
      done()
      return
    }
    misses++
    box.classList.add('is-wrong')
    shake(line)
    window.setTimeout(() => {
      box.classList.remove('is-wrong')
      for (const p of placed.splice(0)) {
        p.copy.remove()
        p.from.classList.remove('is-used')
      }
      syncEmpty()
      if (misses >= 2) hint.hidden = false
    }, 800)
  }

  for (const word of shuffle([...item.answer, ...(item.extra ?? [])])) {
    const tile = button('th-tile', word)
    tile.addEventListener('click', () => {
      if (locked() || tile.classList.contains('is-used')) return
      tile.classList.add('is-used')
      const copy = button('th-tile', word)
      copy.addEventListener('click', () => {
        if (locked()) return
        const at = placed.findIndex((p) => p.copy === copy)
        if (at >= 0) placed.splice(at, 1)
        copy.remove()
        tile.classList.remove('is-used')
        syncEmpty()
      })
      slots.append(copy)
      placed.push({ from: tile, copy })
      syncEmpty()
      if (placed.length === item.answer.length) verify()
    })
    pool.append(tile)
  }
  box.append(line, pool, hint)
  return box
}

function checkItem(ctx: Ctx, item: CheckItem, done: () => void): HTMLElement {
  switch (item.kind) {
    case 'choice':
      return choiceItem(ctx, item, done)
    case 'stress':
      return stressItem(ctx, item, done)
    case 'ending':
      return endingItem(ctx, item, done)
    case 'build':
      return buildItem(ctx, item, done)
  }
}

function checkBlock(ctx: Ctx, sectionId: string, block: Extract<TheoryBlock, { type: 'check' }>): HTMLElement {
  const count = el('span', 'th-check-count')
  const wrap = el(
    'div',
    'th-check',
    el('div', 'th-check-head', el('span', 'th-check-title', block.title ?? 'Проверь себя'), count)
  )
  const total = block.items.length
  let solved = 0
  const sync = (): void => {
    count.textContent = solved >= total ? '✓ всё верно' : `${solved} из ${total}`
    wrap.classList.toggle('is-done', solved >= total)
  }
  sync()
  for (const item of block.items) {
    let counted = false
    wrap.append(
      checkItem(ctx, item, () => {
        if (counted) return
        counted = true
        solved++
        sync()
        if (solved >= total) ctx.onCheckDone(sectionId)
      })
    )
  }
  return wrap
}

/* ---------- Блоки теории ---------- */

function renderBlock(ctx: Ctx, section: TheorySection, block: TheoryBlock): HTMLElement {
  switch (block.type) {
    case 'p':
      return el('p', 'th-p', rich(block.text))

    case 'rule': {
      const box = el('div', 'th-rule', el('p', 'th-rule-text', rich(block.text)))
      if (block.examples?.length) box.append(examplesList(ctx, block.examples))
      return box
    }

    case 'note': {
      const box = el('aside', 'th-note')
      if (block.title) box.append(el('p', 'th-note-title', block.title))
      box.append(el('ul', '', ...block.items.map((t) => el('li', '', rich(t)))))
      return box
    }

    case 'examples':
      return el('div', 'th-examples th-examples--block', ...block.items.map((ex) => exampleRow(ctx, ex)))

    case 'letters':
      return el(
        'div',
        'th-letters',
        ...block.rows.map((row) => {
          const sound = el('span', 'th-sound', el('span', 'th-sound-main', rich(row.sound)))
          if (row.when) sound.append(el('small', '', rich(row.when)))
          const ex = el('span', 'th-letter-ex', spoken(ctx, exampleSay(row.example), rich(row.example.es)))
          if (row.example.ru) ex.append(el('small', '', rich(row.example.ru)))
          const letter = el('span', 'th-letter', row.letter)
          letter.lang = 'es'
          return el('div', 'th-letter-row', letter, sound, ex)
        })
      )

    case 'pairs':
      return el(
        'div',
        'th-pairs',
        ...block.rows.map((row) =>
          el(
            'div',
            'th-pair',
            spoken(ctx, row.say === false ? null : (row.say ?? row.es), document.createTextNode(row.es)),
            el('span', 'th-pair-ru', rich(row.ru))
          )
        )
      )

    case 'conj': {
      const infinitive = el('span', 'th-es th-conj-verb', el('span', '', block.stem), el('span', 'th-inf', block.verb.slice(block.stem.length)))
      infinitive.lang = 'es'
      const head = el('p', 'th-conj-head', spoken(ctx, block.verb, infinitive), el('span', 'th-conj-head-ru', `— ${block.ru}`))
      const sub = el('p', 'th-conj-sub', 'основа ', el('b', '', `${block.stem}-`), ' + окончание')
      const rows = block.rows.map((row) => {
        const form = document.createDocumentFragment()
        form.append(block.stem, el('span', 'th-hl', row.end))
        const left = el('span', 'th-conj-left', el('span', 'th-conj-who', row.who), spoken(ctx, row.say === false ? null : (row.say ?? null), form, 'th-conj-form'))
        left.querySelector('.th-conj-who')?.setAttribute('lang', 'es')
        return el('div', 'th-conj-row', left, el('span', 'th-conj-ru', rich(row.ru)))
      })
      return el('div', 'th-conj', head, sub, el('div', 'th-conj-rows', ...rows))
    }

    case 'endings': {
      const row = el('div', 'th-endings', ...block.items.map((e) => el('span', 'th-ending', e)))
      row.lang = 'es'
      return row
    }

    case 'pattern':
      return el(
        'div',
        'th-pattern',
        el('p', 'th-pattern-title', el('span', 'th-pattern-mark', block.mark), block.title),
        el('p', 'th-pattern-text', rich(block.text)),
        formula(block.tiles),
        examplesList(ctx, block.examples)
      )

    case 'check':
      return checkBlock(ctx, section.id, block)

    case 'summary':
      return el(
        'dl',
        'th-summary',
        ...block.rows.map((row) => el('div', 'th-sum-row', el('dt', '', row.label), el('dd', '', rich(row.text))))
      )
  }
}

/* ---------- Экран ---------- */

/** Экран «Теория» урока: разделы-карточки, строка разделов сверху, проверки после правил. */
export function createTheoryView({ theory, onWords }: TheoryViewOptions): HTMLElement {
  const view = el('div', 'th-view')
  view.setAttribute('role', 'tabpanel')
  view.setAttribute('aria-label', 'Теория урока')

  const nav = el('nav', 'th-nav')
  nav.setAttribute('aria-label', 'Разделы теории')
  const chips = new Map<string, HTMLButtonElement>()
  const sectionEls = new Map<string, HTMLElement>()
  const checksLeft = new Map<string, number>()

  const ctx: Ctx = {
    lessonNumber: theory.lessonNumber,
    onCheckDone: (sectionId) => {
      const left = (checksLeft.get(sectionId) ?? 1) - 1
      checksLeft.set(sectionId, left)
      if (left <= 0) chips.get(sectionId)?.classList.add('is-done')
    },
  }

  const header = el(
    'header',
    'th-header',
    el('p', 'th-kicker', `Урок ${theory.lessonNumber} · теория`),
    el('h2', 'th-title', theory.title),
    el('p', 'th-intro', rich(theory.intro))
  )
  view.append(header, nav)

  theory.sections.forEach((section, i) => {
    checksLeft.set(section.id, section.blocks.filter((b) => b.type === 'check').length)

    const chip = button('th-chip', el('span', 'th-chip-icon', section.icon), section.short)
    chip.addEventListener('click', () => {
      const target = sectionEls.get(section.id)
      if (target) view.scrollTo({ top: target.offsetTop - nav.offsetHeight - 6, behavior: 'smooth' })
    })
    chips.set(section.id, chip)
    nav.append(chip)

    const title = el('h3', 'th-section-title', el('span', 'th-section-num', String(i + 1)), `${section.icon} ${section.title}`)
    const sectionEl = el('section', 'th-section', title)
    sectionEl.dataset.section = section.id
    for (const block of section.blocks) sectionEl.append(renderBlock(ctx, section, block))
    sectionEls.set(section.id, sectionEl)
    view.append(sectionEl)
  })

  const toWords = button('th-to-words', '🃏 Учить слова урока')
  toWords.addEventListener('click', onWords)
  view.append(toWords)

  // Подсветка раздела, который сейчас на экране, и прокрутка строки разделов к нему.
  let active: string | null = null
  function setActive(id: string): void {
    if (id === active) return
    active = id
    for (const [key, chip] of chips) chip.classList.toggle('is-active', key === id)
    const chip = chips.get(id)
    if (chip) nav.scrollTo({ left: chip.offsetLeft - (nav.clientWidth - chip.offsetWidth) / 2, behavior: 'smooth' })
  }
  function syncActive(): void {
    const line = view.scrollTop + nav.offsetHeight + view.clientHeight * 0.25
    let current = theory.sections[0]?.id ?? ''
    for (const [id, sectionEl] of sectionEls) if (sectionEl.offsetTop <= line) current = id
    // В самом низу — последний раздел, даже если он короткий.
    if (view.scrollTop + view.clientHeight >= view.scrollHeight - 4) current = theory.sections.at(-1)?.id ?? current
    if (current) setActive(current)
  }
  let frame = 0
  view.addEventListener(
    'scroll',
    () => {
      if (frame) return
      frame = requestAnimationFrame(() => {
        frame = 0
        syncActive()
      })
    },
    { passive: true }
  )
  requestAnimationFrame(syncActive)

  return view
}
