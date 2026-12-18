/**
 * Звук, пока открыт микрофон голосового режима.
 *
 * Голосовой ответ — не касание экрана, а iPhone не даёт `<audio>` заиграть без касания: запись
 * слова после ответа голосом шла без звука. Поэтому в это время записи слов и звуки интерфейса
 * играем через AudioContext голосового режима — его запустили касанием по 🎙, и дальше он играет
 * сам. Микрофон с эхоподавлением при этом звук не глушит (iOS 27.2: громкость обычная,
 * из основного динамика; WebKit 326286).
 */
import { onVoiceStop, voicePlaybackContext } from './engine'

/** Что сейчас играет (или грузится) через голосовой режим. */
const playing = new Set<VoicePlayback>()
// Микрофон выключили — всё, что играло через него, считается доигравшим.
onVoiceStop(() => {
  for (const p of [...playing]) p.stop()
})

/** Разобранные записи по адресу: слово урока звучит не раз, второй раз — без задержки. */
const buffers = new Map<string, Promise<AudioBuffer>>()
const MAX_BUFFERS = 40

function decoded(ctx: AudioContext, src: string): Promise<AudioBuffer> {
  const hit = buffers.get(src)
  if (hit) {
    // Свежий — в конец очереди, чтобы его не выкинуло первым.
    buffers.delete(src)
    buffers.set(src, hit)
    return hit
  }
  const job = fetch(src)
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`)
      return r.arrayBuffer()
    })
    .then((data) => ctx.decodeAudioData(data))
  job.catch(() => buffers.delete(src))
  buffers.set(src, job)
  while (buffers.size > MAX_BUFFERS) buffers.delete(buffers.keys().next().value!)
  return job
}

export type VoicePlayback = {
  /** Шлёт 'ended', когда звук кончился (или его остановили), и 'error', если не загрузился. */
  events: EventTarget
  stop(): void
}

/**
 * Играет файл через AudioContext голосового режима; null — микрофон не открыт, играйте как обычно.
 * onDone — один раз, когда звук кончился, остановлен или не загрузился.
 */
export function playThroughVoice(src: string, volume = 1, onDone?: () => void): VoicePlayback | null {
  const ctx = voicePlaybackContext()
  if (!ctx) return null
  const events = new EventTarget()
  let node: AudioBufferSourceNode | null = null
  let finished = false
  const finish = (type: 'ended' | 'error'): void => {
    if (finished) return
    finished = true
    node = null
    playing.delete(playback)
    onDone?.()
    events.dispatchEvent(new Event(type))
  }
  decoded(ctx, src).then(
    (buffer) => {
      if (finished) return
      const n = ctx.createBufferSource()
      n.buffer = buffer
      const gain = ctx.createGain()
      gain.gain.value = volume
      n.connect(gain).connect(ctx.destination)
      n.onended = () => finish('ended')
      node = n
      n.start()
    },
    () => finish('error')
  )
  const playback: VoicePlayback = {
    events,
    stop(): void {
      if (finished) return
      const n = node
      if (n) {
        n.onended = null
        try {
          n.stop()
        } catch {
          // уже остановлен
        }
      }
      finish('ended')
    },
  }
  playing.add(playback)
  return playback
}
