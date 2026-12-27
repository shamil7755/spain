import {
  UI_SOUND_ACTIONS,
  UI_SOUND_VARIANTS,
  getUiSoundPrefs,
  playUiSound,
  previewUiSound,
  updateUiSoundPrefs,
} from './uiSounds'
import { getMotionEnabled, setMotionEnabled } from './motion'
import { PALETTES, getPalette, setPalette } from './palette'
import { getRecallFirst, setRecallFirst } from './recall'
import { createOfflineGroup } from './offline'

function h<K extends keyof HTMLElementTagNameMap>(tag: K, className?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text) node.textContent = text
  return node
}

function switchRow(label: string, checked: boolean, onChange: (v: boolean) => void): HTMLElement {
  const row = h('label', 'settings-row settings-switch')
  const text = h('span', 'settings-row-label', label)
  const input = h('input')
  input.type = 'checkbox'
  input.checked = checked
  input.setAttribute('role', 'switch')
  input.addEventListener('change', () => onChange(input.checked))
  row.append(text, input)
  return row
}

const PALETTE_GROUPS = [
  { id: 'calm', title: 'Спокойные' },
  { id: 'bright', title: 'Красочные' },
  { id: 'light', title: 'Светлые' },
] as const

function createColorsGroup(): HTMLElement {
  const group = h('section', 'settings-group')
  group.append(h('h2', 'settings-group-title', 'Цветовая схема'))
  const buttons: HTMLButtonElement[] = []

  for (const g of PALETTE_GROUPS) {
    group.append(h('p', 'settings-subtitle', g.title))
    const grid = h('div', 'settings-palettes')
    grid.setAttribute('role', 'radiogroup')
    grid.setAttribute('aria-label', `${g.title} цветовые схемы`)
    for (const p of PALETTES.filter((x) => x.group === g.id)) {
      const b = h('button', 'settings-palette')
      b.type = 'button'
      b.setAttribute('role', 'radio')
      b.setAttribute('aria-checked', String(getPalette() === p.id))
      const sw = h('span', 'settings-palette-swatch')
      sw.style.background = `linear-gradient(135deg, ${p.bg} 0 45%, ${p.accent} 45% 72%, ${p.word} 72%)`
      b.append(sw, h('span', '', p.label))
      b.addEventListener('click', () => {
        setPalette(p.id)
        buttons.forEach((x) => x.setAttribute('aria-checked', String(x === b)))
      })
      buttons.push(b)
      grid.append(b)
    }
    group.append(grid)
  }
  return group
}

/**
 * Звуки внутри карточки. За сессию ответов бывают сотни, и звук на каждое нажатие быстро
 * надоедает, поэтому по умолчанию звуки выключены, а настройки спрятаны в раскрывающийся
 * раздел — для тех, кто захочет их включить.
 */
function createSoundsGroup(): HTMLElement {
  const prefs = getUiSoundPrefs()
  const group = h('details', 'settings-group settings-collapsible')
  const summary = h('summary', 'settings-summary')
  const summaryText = h('span', 'settings-group-title', 'Звуки внутри карточки')
  const summaryState = h('span', 'settings-summary-state')
  const syncState = () => {
    summaryState.textContent = getUiSoundPrefs().enabled ? 'вкл' : 'выкл'
  }
  syncState()
  summary.append(summaryText, summaryState)
  group.append(summary)

  const body = h('div', 'settings-collapsible-body')
  const actionsBox = h('div', 'settings-sound-actions')
  actionsBox.classList.toggle('is-disabled', !prefs.enabled)

  body.append(
    h('p', 'settings-note', 'Короткие звуки на ответы и нажатия. По умолчанию выключены — при сотнях ответов за занятие они быстро надоедают. Озвучка слов от этого не зависит.'),
    switchRow('Включить звуки', prefs.enabled, (v) => {
      updateUiSoundPrefs({ enabled: v })
      actionsBox.classList.toggle('is-disabled', !v)
      syncState()
      if (v) playUiSound('tap')
    })
  )

  const volRow = h('label', 'settings-row settings-volume')
  volRow.append(h('span', 'settings-row-label', 'Громкость'))
  const vol = h('input')
  vol.type = 'range'
  vol.min = '0'
  vol.max = '100'
  vol.step = '5'
  vol.value = String(Math.round(prefs.volume * 100))
  const volValue = h('span', 'settings-volume-value', `${vol.value}%`)
  vol.addEventListener('input', () => {
    volValue.textContent = `${vol.value}%`
    updateUiSoundPrefs({ volume: Number(vol.value) / 100 })
  })
  vol.addEventListener('change', () => previewUiSound('know', getUiSoundPrefs().choice.know || 1))
  volRow.append(vol, volValue)
  actionsBox.append(volRow)

  actionsBox.append(h('p', 'settings-note', 'Выбери звук для каждого действия: нажми на вариант — он прозвучит и сохранится.'))

  for (const action of UI_SOUND_ACTIONS) {
    const row = h('div', 'settings-sound-row')
    row.append(h('span', 'settings-row-label', action.label))
    const chipsBox = h('div', 'settings-chips')
    chipsBox.setAttribute('role', 'radiogroup')
    chipsBox.setAttribute('aria-label', action.label)

    const chips: HTMLButtonElement[] = []
    for (let v = 0; v <= UI_SOUND_VARIANTS; v++) {
      const chip = h('button', 'settings-chip', v === 0 ? 'Выкл' : String(v))
      chip.type = 'button'
      chip.setAttribute('role', 'radio')
      chip.setAttribute('aria-checked', String(prefs.choice[action.id] === v))
      chip.addEventListener('click', () => {
        updateUiSoundPrefs({ choice: { [action.id]: v } })
        chips.forEach((c, i) => c.setAttribute('aria-checked', String(i === v)))
        if (v) previewUiSound(action.id, v)
      })
      chips.push(chip)
      chipsBox.append(chip)
    }
    row.append(chipsBox)
    actionsBox.append(row)
  }
  body.append(actionsBox)
  group.append(body)
  return group
}

export function createSettingsPanel(): HTMLElement {
  const root = h('div', 'settings')

  const motion = h('section', 'settings-group')
  motion.append(h('h2', 'settings-group-title', 'Анимации'))
  motion.append(switchRow('Анимации и конфетти', getMotionEnabled(), setMotionEnabled))

  const study = h('section', 'settings-group')
  study.append(
    h('h2', 'settings-group-title', 'Карточки'),
    switchRow('Сначала вспомнить', getRecallFirst(), setRecallFirst),
    h('p', 'settings-note', 'У слов, на которые ты уже отвечал, перевод и картинка сперва скрыты: вспомни сам, потом нажми и проверь.')
  )

  const offline = createOfflineGroup()
  root.append(study, ...(offline ? [offline] : []), createColorsGroup(), motion, createSoundsGroup(), createVersionNote())
  return root
}

/** Подпись внизу настроек: какая версия открыта и когда её собрали на сервере. */
function createVersionNote(): HTMLElement {
  const built = new Date(__BUILD_TIME__)
  const when = built.toLocaleString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
  const commit = __APP_COMMIT__ ? ` (${__APP_COMMIT__})` : ''
  return h('p', 'settings-version', `Версия ${__APP_VERSION__}${commit} · обновлена ${when}`)
}
