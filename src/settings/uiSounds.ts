/**
 * Звуки интерфейса. Файлы лежат в `src/assets/ui-sounds/<действие>-<вариант>.mp3`
 * (сделаны Earshot, свободны для любого использования). Для каждого действия пользователь
 * выбирает в «Настройках» вариант 1–3 или «без звука», общую громкость и общий выключатель.
 *
 * Играем через `<audio>`, а не Web Audio: из файла на диске (file://) fetch к соседним
 * файлам браузер запрещает, а `<audio>` работает везде. Исключение — пока открыт микрофон
 * голосового режима: тогда через его звук, иначе iPhone не включит звук после ответа голосом.
 */
import { playThroughVoice } from '../voice/playback'

const files = import.meta.glob('../assets/ui-sounds/*.mp3', {
  eager: true,
  import: 'default',
}) as Record<string, string>

export const UI_SOUND_ACTIONS = [
  { id: 'know', label: 'Ответ «знаю»' },
  { id: 'learn', label: 'Ответ «учить»' },
  { id: 'swipe', label: 'Свайп карточки' },
  { id: 'tap', label: 'Нажатие кнопки' },
  { id: 'tab', label: 'Смена вкладки' },
  { id: 'mastered', label: 'Слово освоено' },
  { id: 'complete', label: 'Урок завершён' },
] as const

export type UiSoundAction = (typeof UI_SOUND_ACTIONS)[number]['id']

export const UI_SOUND_VARIANTS = 3

export type UiSoundPrefs = {
  enabled: boolean
  /** 0..1 */
  volume: number
  /** 0 = без звука, 1..3 = номер варианта */
  choice: Record<UiSoundAction, number>
}

// v2: звуки стали по умолчанию выключенными — прежние сохранённые «вкл» не переносим.
const STORAGE_KEY = 'mnemonic-ui-sounds-v2'

function defaults(): UiSoundPrefs {
  return {
    enabled: false,
    volume: 0.6,
    choice: { know: 1, learn: 1, swipe: 1, tap: 1, tab: 1, mastered: 1, complete: 1 },
  }
}

let prefs: UiSoundPrefs = load()

function load(): UiSoundPrefs {
  const base = defaults()
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return base
    const saved = JSON.parse(raw) as Partial<UiSoundPrefs>
    return {
      enabled: typeof saved.enabled === 'boolean' ? saved.enabled : base.enabled,
      volume: typeof saved.volume === 'number' ? Math.min(1, Math.max(0, saved.volume)) : base.volume,
      choice: { ...base.choice, ...(saved.choice ?? {}) },
    }
  } catch {
    return base
  }
}

function save(): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(prefs))
  } catch {
    /* приватный режим — настройки живут до закрытия вкладки */
  }
}

export function getUiSoundPrefs(): UiSoundPrefs {
  return { ...prefs, choice: { ...prefs.choice } }
}

export function updateUiSoundPrefs(patch: Partial<Omit<UiSoundPrefs, 'choice'>> & { choice?: Partial<Record<UiSoundAction, number>> }): void {
  prefs = {
    enabled: patch.enabled ?? prefs.enabled,
    volume: patch.volume ?? prefs.volume,
    choice: { ...prefs.choice, ...(patch.choice ?? {}) } as Record<UiSoundAction, number>,
  }
  save()
}

function srcFor(action: UiSoundAction, variant: number): string | undefined {
  return files[`../assets/ui-sounds/${action}-${variant}.mp3`]
}

/** Несколько элементов на файл, чтобы быстрые повторы не обрывали друг друга. */
const pool = new Map<string, HTMLAudioElement[]>()

function playSrc(src: string, volume: number): void {
  if (playThroughVoice(src, volume)) return
  let list = pool.get(src)
  if (!list) {
    list = []
    pool.set(src, list)
  }
  let audio = list.find((a) => a.paused || a.ended)
  if (!audio) {
    if (list.length >= 3) {
      audio = list[0]!
    } else {
      audio = new Audio(src)
      audio.preload = 'auto'
      list.push(audio)
    }
  }
  audio.volume = volume
  audio.currentTime = 0
  void audio.play().catch(() => {})
}

/** Проигрывает звук действия по настройкам пользователя (или ничего, если он выключен). */
export function playUiSound(action: UiSoundAction): void {
  if (!prefs.enabled || prefs.volume <= 0) return
  const variant = prefs.choice[action]
  if (!variant) return
  const src = srcFor(action, variant)
  if (src) playSrc(src, prefs.volume)
}

/** Прослушать вариант в настройках — играет даже при выключенном общем звуке. */
export function previewUiSound(action: UiSoundAction, variant: number): void {
  const src = srcFor(action, variant)
  if (src) playSrc(src, prefs.volume > 0 ? prefs.volume : 0.6)
}
