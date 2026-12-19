import { assetKey, lessonFolderKey } from '../shared/wordKey'
import { playThroughVoice, type VoicePlayback } from '../voice/playback'

const modules = import.meta.glob('../assets/audio/**/*.{mp3,wav,ogg,m4a,aac,webm}', {
  eager: true,
  import: 'default',
}) as Record<string, string>

function fileStem(path: string): string {
  const name = path.split('/').pop() ?? ''
  return assetKey(name.replace(/\.(mp3|wav|ogg|m4a|aac|webm)$/i, ''))
}

const BY_LESSON_AND_STEM: Record<string, string> = {}
const BY_STEM: Record<string, string> = {}
for (const path of Object.keys(modules)) {
  const stem = fileStem(path)
  const url = modules[path]
  const parts = path.split('/')
  const folder = parts[parts.length - 2] ?? ''
  if (folder.startsWith('lesson-') && stem && url) {
    BY_LESSON_AND_STEM[`${folder}/${stem}`] = url
    continue
  }
  if (stem && url) {
    BY_STEM[stem] = url
  }
}

/** @param asset см. {@link import('./cardImages').getCardImageSrc} — то же явное имя файла из `words.json`. */
export function getCardAudioSrc(lessonNumber: number, es: string, asset?: string): string | undefined {
  const key = assetKey(asset ?? es)
  if (!key) return undefined
  return BY_LESSON_AND_STEM[`${lessonFolderKey(lessonNumber)}/${key}`] ?? BY_STEM[key]
}

/** Запись слова из любого урока (первая по порядку уроков) — для примеров в теории. */
export function getAnyLessonAudioSrc(text: string): string | undefined {
  const key = assetKey(text)
  if (!key) return undefined
  for (let n = 1; n <= 16; n++) {
    const src = BY_LESSON_AND_STEM[`${lessonFolderKey(n)}/${key}`]
    if (src) return src
  }
  return BY_STEM[key]
}

let player: HTMLAudioElement | null = null
/** Запись, которая играет через голосовой режим (см. src/voice/playback.ts); null — нет такой. */
let voicePlayback: VoicePlayback | null = null

/** Звучит ли сейчас слово карточки — голосовой режим в это время не слушает, иначе «услышит» запись. */
export function isCardAudioPlaying(): boolean {
  return Boolean(voicePlayback) || Boolean(player && !player.paused && !player.ended)
}

/**
 * Пока открыт микрофон голосового режима, запись играет через его звук (иначе iPhone её
 * не включит — ответ голосом не касание); в остальное время — обычным `<audio>`.
 *
 * @returns то, на чём ждать `ended` / `error`, либо `null`, если для слова нет звукового
 *   файла — тогда ничего не проигрывается.
 */
export function playCardAudio(lessonNumber: number, es: string, asset?: string): EventTarget | null {
  const src = getCardAudioSrc(lessonNumber, es, asset)
  if (!src) return null
  voicePlayback?.stop()
  player?.pause()
  const viaVoice = playThroughVoice(src, 1, () => {
    if (voicePlayback === viaVoice) voicePlayback = null
  })
  if (viaVoice) {
    voicePlayback = viaVoice
    return viaVoice.events
  }
  if (!player) {
    player = new Audio()
    player.preload = 'auto'
  }
  player.src = src
  player.currentTime = 0
  void player.play().catch(() => {})
  return player
}
