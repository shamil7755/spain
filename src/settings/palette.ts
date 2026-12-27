import { syncTelegramColors } from '../auth/telegramUi'

/** Цветовая палитра приложения: значение атрибута data-palette на <html> (см. theme-fiesta.css). */
export const PALETTES = [
  { id: 'dusk', label: 'Сумерки', group: 'calm', bg: '#1a1c2a', accent: '#a89cf0', word: '#e8d6a8' },
  { id: 'sea', label: 'Море', group: 'calm', bg: '#0f1d24', accent: '#63b3b0', word: '#d7ece6' },
  { id: 'sage', label: 'Шалфей', group: 'calm', bg: '#1b1e1c', accent: '#93b59c', word: '#ece3c9' },
  { id: 'fiesta', label: 'Тихая фиеста', group: 'calm', bg: '#1a1526', accent: '#c886a8', word: '#e2c890' },
  { id: 'slate', label: 'Сланец', group: 'calm', bg: '#181c22', accent: '#82a8d8', word: '#f2f4f7' },
  { id: 'mocha', label: 'Мокко', group: 'bright', bg: '#1e1e2e', accent: '#cba6f7', word: '#fab387' },
  { id: 'tokyo', label: 'Токио', group: 'bright', bg: '#1a1b26', accent: '#7aa2f7', word: '#e0af68' },
  { id: 'rose', label: 'Роза и сосна', group: 'bright', bg: '#191724', accent: '#c4a7e7', word: '#f6c177' },
  { id: 'dracula', label: 'Вампир', group: 'bright', bg: '#282a36', accent: '#bd93f9', word: '#f1fa8c' },
  { id: 'retro', label: 'Ретро', group: 'bright', bg: '#282828', accent: '#fe8019', word: '#fabd2f' },
  { id: 'paper', label: 'Бумага', group: 'light', bg: '#f7f4ee', accent: '#5a4fcf', word: '#8a4312' },
  { id: 'ice', label: 'Лёд', group: 'light', bg: '#f1f5f9', accent: '#1f62b0', word: '#17506f' },
] as const

export type PaletteId = (typeof PALETTES)[number]['id']

const STORAGE_KEY = 'mnemonic-palette-v1'
const DEFAULT: PaletteId = 'dusk'

function isPalette(v: unknown): v is PaletteId {
  return PALETTES.some((p) => p.id === v)
}

let current: PaletteId = (() => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (isPalette(saved)) return saved
  } catch {
    /* ignore */
  }
  return DEFAULT
})()

function apply(): void {
  document.documentElement.dataset.palette = current
  const meta = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]')
  const bg = PALETTES.find((p) => p.id === current)!.bg
  if (meta) meta.content = bg
}
apply()

export function getPalette(): PaletteId {
  return current
}

export function setPalette(id: PaletteId): void {
  current = id
  try {
    localStorage.setItem(STORAGE_KEY, id)
  } catch {
    /* ignore */
  }
  apply()
  syncTelegramColors()
}
