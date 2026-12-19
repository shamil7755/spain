import { assetKey, lessonFolderKey } from '../../shared/wordKey'
import { getAnyLessonAudioSrc, getCardAudioSrc } from '../cardAudio'

/*
 * Звук примеров в теории. Свои записи теории лежат в src/assets/theory-audio/lesson-XX/
 * (ставит tools/eleven_words.py install … --theory N), а слова урока берутся из обычной
 * озвучки карточек — тот же голос Clara.
 */
const files = import.meta.glob('../../assets/theory-audio/**/*.mp3', {
  eager: true,
  import: 'default',
}) as Record<string, string>

const BY_FOLDER_AND_KEY: Record<string, string> = {}
for (const [path, url] of Object.entries(files)) {
  const parts = path.split('/')
  const folder = parts[parts.length - 2] ?? ''
  const stem = (parts[parts.length - 1] ?? '').replace(/\.mp3$/i, '')
  BY_FOLDER_AND_KEY[`${folder}/${stem}`] = url
}

/**
 * Имя файла записи: «¿Tú trabajas?» → «tu-trabajas-q», «Él no habla.» → «el-no-habla».
 * Вопрос и утверждение звучат по-разному, поэтому у вопроса своё имя.
 * Копия — theory_key в tools/eleven_words.py: менять только вместе.
 */
export function theoryAudioKey(say: string): string {
  const base = assetKey(say.replace(/[¿?¡!.,;:…«»"]/g, ' '))
  return /\?\s*$/.test(say) ? `${base}-q` : base
}

export function theoryAudioSrc(lessonNumber: number, say: string): string | undefined {
  return (
    BY_FOLDER_AND_KEY[`${lessonFolderKey(lessonNumber)}/${theoryAudioKey(say)}`] ??
    getCardAudioSrc(lessonNumber, say) ??
    getAnyLessonAudioSrc(say)
  )
}

let player: HTMLAudioElement | null = null
let playingButton: HTMLElement | null = null

function clearPlaying(): void {
  playingButton?.classList.remove('is-playing')
  playingButton = null
}

/** Играет запись; кнопка мигает, пока звучит. Новая запись обрывает прежнюю. */
export function playTheoryAudio(src: string, button?: HTMLElement): void {
  stopTheoryAudio()
  if (!player) {
    player = new Audio()
    player.preload = 'auto'
    player.addEventListener('ended', clearPlaying)
    player.addEventListener('error', clearPlaying)
  }
  player.src = src
  player.currentTime = 0
  if (button) {
    playingButton = button
    button.classList.add('is-playing')
  }
  void player.play().catch(clearPlaying)
}

export function stopTheoryAudio(): void {
  player?.pause()
  clearPlaying()
}
