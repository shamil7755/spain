/**
 * Распознавание речи прямо в телефоне: движок Vosk (сборка Vosklet 1.2.1 в `public/vosk/`,
 * лицензия MIT) и маленькие модели языка с нашего сервера (`/models/`, 40 и 46 МБ).
 * Модель скачивается один раз и лежит в Cache Storage. Распознаватель выбирает только из
 * переданных фраз (слова урока) плюс «[unk]» — «что-то другое»: так он точнее и быстрее.
 *
 * Встроенное распознавание iOS не годится: на iOS 27 после первого сеанса глохнет и оно,
 * и запись с микрофона (WebKit 321436). Всё здесь сначала проверено страницей
 * `public/voice-test.html` на iPhone.
 *
 * Нужна изоляция страницы — сервер отдаёт её с заголовками COOP/COEP, без них нет
 * SharedArrayBuffer. В офлайн-сборке (file://) и в веб-версии Telegram (iframe) режима нет.
 */

export type VoiceLang = 'es' | 'ru'

export type LoadProgress = { stage: 'download'; got: number; total: number } | { stage: 'load' }

export type VoiceHandlers = {
  /** false — звук сейчас не отдаём распознавателю (играет запись, карточка меняется). */
  canHear(): boolean
  onPartial(text: string): void
  /** voicedMs — сколько в этой фразе было голоса: короткий стук или шорох попыткой не считаем. */
  onFinal(text: string, voicedMs: number): void
}

type Model = { findWord(word: string): number }
type Recognizer = EventTarget & {
  acceptWaveform(data: Float32Array): void
  setEndpointerMode?: (mode: unknown) => void
  delete(processCurrent?: boolean): Promise<void>
}
type VoskletModule = {
  createModel(url: string, path: string, id: string): Promise<Model>
  createRecognizerWithGrm(model: Model, sampleRate: number, grammar: string): Promise<Recognizer>
  EpMode?: Record<string, unknown>
}
type WindowWithVosklet = Window & { loadVosklet?: () => Promise<VoskletModule> }

const MODELS: Record<VoiceLang, { url: string; path: string; id: string; mb: number }> = {
  es: { url: 'models/vosk-model-small-es-0.42.tar.gz', path: 'vosk-es', id: 'vosk-model-small-es-0.42', mb: 39.9 },
  ru: { url: 'models/vosk-model-small-ru-0.22.tar.gz', path: 'vosk-ru', id: 'vosk-model-small-ru-0.22', mb: 46.2 },
}

/** Кусок звука для распознавателя: 2048 отсчётов ≈ 43 мс при 48 кГц. Меньше — быстрее ответ. */
const CHUNK = 2048

/** Почему голосовой режим здесь не запустится; null — всё есть. */
export function voiceUnsupportedReason(): string | null {
  if (!/^https?:$/.test(location.protocol)) return 'Голосом можно отвечать только в приложении с сервера'
  if (!window.crossOriginIsolated) return 'Здесь голосовой режим не работает (нет изоляции страницы)'
  if (typeof AudioWorkletNode !== 'function' || !navigator.mediaDevices?.getUserMedia)
    return 'Этот браузер не умеет записывать звук'
  if (typeof DecompressionStream !== 'function' || typeof caches !== 'object') return 'Слишком старый браузер'
  return null
}

// ---------- движок и модели ----------

let scriptPromise: Promise<void> | null = null
function loadScript(): Promise<void> {
  if ((window as WindowWithVosklet).loadVosklet) return Promise.resolve()
  if (!scriptPromise) {
    scriptPromise = new Promise((resolve, reject) => {
      const s = document.createElement('script')
      s.src = 'vosk/Vosklet.js'
      s.onload = () => resolve()
      s.onerror = () => {
        scriptPromise = null
        s.remove()
        reject(new Error('Не загрузился движок распознавания'))
      }
      document.head.appendChild(s)
    })
  }
  return scriptPromise
}

let modulePromise: Promise<VoskletModule> | null = null
function getModule(): Promise<VoskletModule> {
  if (!modulePromise) {
    modulePromise = loadScript().then(() => (window as WindowWithVosklet).loadVosklet!())
    modulePromise.catch(() => (modulePromise = null))
  }
  return modulePromise
}

/**
 * Vosklet сам умеет качать модель в Cache Storage, но в версии 1.2.1 из кеша распаковывает её
 * не тем числом раз — со второго запуска модель не грузится. Поэтому качаем сами и кладём файл
 * в его хранилище ровно под тем ключом, который он проверяет (`путь?id`): тогда он всегда идёт
 * по пути «уже скачано». Архив — tar.gz с верхней папкой: распаковщик её отбрасывает.
 */
async function ensureModelFile(lang: VoiceLang, onProgress: (p: LoadProgress) => void): Promise<void> {
  const m = MODELS[lang]
  const cache = await caches.open('Vosklet')
  const key = m.path + '?' + m.id
  if (await cache.match(key)) return
  for (const old of await cache.keys(m.path, { ignoreSearch: true })) await cache.delete(old)
  const res = await fetch(m.url, { cache: 'no-store' })
  if (!res.ok || !res.body) throw new Error('Модель не скачалась (сервер ответил ' + res.status + ')')
  const total = Number(res.headers.get('Content-Length')) || m.mb * 1e6
  const reader = res.body.getReader()
  const parts: Uint8Array[] = []
  let got = 0
  onProgress({ stage: 'download', got, total })
  for (;;) {
    const { done, value } = await reader.read()
    if (done) break
    parts.push(value)
    got += value.byteLength
    onProgress({ stage: 'download', got, total })
  }
  await cache.put(key, new Response(new Blob(parts as BlobPart[]), { headers: { 'Content-Type': 'application/gzip' } }))
  // Попросим систему не чистить хранилище — иначе модель придётся качать заново.
  void navigator.storage?.persist?.().catch(() => false)
}

const models: Partial<Record<VoiceLang, Model>> = {}
const modelLoads: Partial<Record<VoiceLang, Promise<Model>>> = {}

function loadModel(lang: VoiceLang, onProgress: (p: LoadProgress) => void): Promise<Model> {
  const ready = models[lang]
  if (ready) return Promise.resolve(ready)
  let pending = modelLoads[lang]
  if (!pending) {
    pending = (async () => {
      const M = await getModule()
      await ensureModelFile(lang, onProgress)
      await freeWorker()
      onProgress({ stage: 'load' })
      const m = MODELS[lang]
      const model = await M.createModel(m.url, m.path, m.id)
      models[lang] = model
      return model
    })()
    modelLoads[lang] = pending
    pending.catch(() => delete modelLoads[lang])
  }
  return pending
}

// ---------- распознаватель ----------

type Live = { lang: VoiceLang; rec: Recognizer; sampleRate: number; grammarKey: string; dead: boolean }
let live: Live | null = null

/**
 * Движок собран с одним рабочим потоком, и живой распознаватель занимает его целиком:
 * пока он жив, ни модель не загрузится, ни второй распознаватель не запустится — их задачи
 * просто ждут в очереди. Поэтому перед ними старый распознаватель удаляем.
 */
async function freeWorker(): Promise<void> {
  const old = live
  if (!old) return
  live = null
  old.dead = true // после удаления текст события указывает на освобождённую память
  await old.rec.delete()
}

/** Фраза в том виде, который знает модель (с ударением или без); null — модель её не знает. */
function knownForm(model: Model, phrase: string): string | null {
  const out: string[] = []
  for (const word of phrase.split(' ')) {
    const plain = word.normalize('NFD').replace(/\p{M}+/gu, '').normalize('NFC')
    const known = [word, plain, word.replace(/ё/g, 'е')].find((v) => model.findWord(v) > 0)
    if (!known) return null
    out.push(known)
  }
  return out.join(' ')
}

/*
 * Vosklet передаёт в событие не сам текст, а адрес строки внутри распознавателя и читает её
 * чуть позже. Если за это время распознаватель обработал следующий кусок звука, строку уже
 * переписал новый промежуточный результат: итог фразы приходит как {"partial": ""}
 * (так было в WebKit). Тип события при этом верный — итогом считаем последнюю догадку.
 */
let lastPartial = ''
let voicedMs = 0

function onResult(detail: unknown, final: boolean): void {
  let text = ''
  let isText = false
  try {
    const j = (typeof detail === 'string' ? JSON.parse(detail) : detail) as { text?: unknown; partial?: unknown } | null
    isText = typeof j?.text === 'string'
    text = String((isText ? j?.text : j?.partial) ?? '').trim()
  } catch {
    text = ''
  }
  if (final) {
    if (!isText) text = lastPartial
    lastPartial = ''
    const voiced = voicedMs
    voicedMs = 0
    if (text) handlers?.onFinal(text, voiced)
    return
  }
  if (text && text !== lastPartial) {
    lastPartial = text
    handlers?.onPartial(text)
  }
}

async function ensureRecognizer(lang: VoiceLang, phrases: string[], onProgress: (p: LoadProgress) => void): Promise<Set<string>> {
  const model = await loadModel(lang, onProgress)
  const known = new Set<string>()
  for (const p of phrases) {
    const form = knownForm(model, p)
    if (form) known.add(form)
  }
  const sampleRate = audio().sampleRate
  const grammarKey = [...known].sort().join('|')
  if (live && live.lang === lang && live.sampleRate === sampleRate && live.grammarKey === grammarKey) return known
  await freeWorker()
  const M = await getModule()
  const rec = await M.createRecognizerWithGrm(model, sampleRate, JSON.stringify([...known, '[unk]']))
  const shortAnswers = M.EpMode?.ANSWER_SHORT
  if (shortAnswers !== undefined && typeof rec.setEndpointerMode === 'function') rec.setEndpointerMode(shortAnswers)
  const entry: Live = { lang, rec, sampleRate, grammarKey, dead: false }
  rec.addEventListener('partialResult', (ev) => entry.dead || onResult((ev as CustomEvent).detail, false))
  rec.addEventListener('result', (ev) => entry.dead || onResult((ev as CustomEvent).detail, true))
  live = entry
  lastPartial = ''
  voicedMs = 0
  return known
}

// ---------- звук и микрофон ----------

let ctx: AudioContext | null = null
let captureReady: Promise<void> | null = null
let captureNode: AudioWorkletNode | null = null
let micStream: MediaStream | null = null
let micSource: MediaStreamAudioSourceNode | null = null
let handlers: VoiceHandlers | null = null
let calibration: number[] = []
let threshold = 0.02

function audio(): AudioContext {
  if (!ctx) throw new Error('Звук не запущен')
  return ctx
}

/** Вызывать прямо в обработчике нажатия, до первого await: iOS запускает звук только от касания. */
export function unlockVoiceAudio(): void {
  if (!ctx) {
    const Ctor = window.AudioContext ?? (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext
    ctx = new Ctor()
  }
  if (ctx.state !== 'running') void ctx.resume().catch(() => {})
}

async function openMic(): Promise<void> {
  const c = audio()
  if (!captureReady) {
    captureReady = c.audioWorklet.addModule('vosk/capture-worklet.js')
    captureReady.catch(() => (captureReady = null))
  }
  await captureReady
  if (!micStream) {
    micStream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true, channelCount: 1 },
      video: false,
    })
  }
  if (c.state !== 'running') await Promise.race([c.resume(), new Promise((r) => setTimeout(r, 600))])
  if (!captureNode) {
    captureNode = new AudioWorkletNode(c, 'mnemo-capture', {
      numberOfInputs: 1,
      numberOfOutputs: 1,
      outputChannelCount: [1],
      channelCount: 1,
      channelCountMode: 'explicit',
      processorOptions: { size: CHUNK },
    })
    captureNode.port.onmessage = (ev: MessageEvent<Float32Array>) => onChunk(ev.data)
    captureNode.connect(c.destination) // выход — тишина; без подключения Safari может не крутить узел
  }
  if (!micSource) {
    micSource = c.createMediaStreamSource(micStream)
    micSource.connect(captureNode)
    calibration = []
  }
}

function onChunk(buf: Float32Array): void {
  let sum = 0
  for (let i = 0; i < buf.length; i++) sum += buf[i]! * buf[i]!
  const rms = Math.sqrt(sum / buf.length)
  if (calibration.length < 12) {
    // Первые полсекунды — уровень тишины: голосом считаем то, что заметно громче.
    calibration.push(rms)
    if (calibration.length === 12) {
      const sorted = [...calibration].sort((a, b) => a - b)
      // Если человек заговорил сразу, «тишина» окажется голосом — поэтому порог не выше 0.05.
      threshold = Math.min(0.05, Math.max(0.012, sorted[6]! * 3))
    }
  }
  if (!live || !handlers || !handlers.canHear()) return
  if (rms > threshold) voicedMs += (buf.length / audio().sampleRate) * 1000
  live.rec.acceptWaveform(buf)
}

/** Состояние микрофона: включён ли он сейчас. */
export function isVoiceListening(): boolean {
  return handlers !== null
}

/**
 * AudioContext голосового режима, пока открыт микрофон (иначе null). Через него в это время
 * играют записи слов и звуки интерфейса (src/voice/playback.ts): его запустили касанием по 🎙,
 * а `<audio>` iPhone без касания не включит — голосовой ответ касанием не считается.
 */
export function voicePlaybackContext(): AudioContext | null {
  return micStream && ctx && ctx.state === 'running' ? ctx : null
}

/*
 * Запуски идут строго по очереди: распознаватель один, и два одновременных пересоздания
 * заняли бы единственный рабочий поток навсегда. `session` отменяет запуск, который
 * успели выключить или сменить, пока качалась или грузилась модель.
 */
let queue: Promise<unknown> = Promise.resolve()
let session = 0

/**
 * Запускает распознавание: при первом разе скачивает модель (onProgress), открывает микрофон
 * и начинает отдавать звук распознавателю. Возвращает фразы, которые модель знает, — в том
 * виде, в каком она их узнаёт; null — запуск отменили.
 */
export function startVoice(
  lang: VoiceLang,
  phrases: string[],
  h: VoiceHandlers,
  onProgress: (p: LoadProgress) => void
): Promise<Set<string> | null> {
  const my = ++session
  handlers = null
  const job = async (): Promise<Set<string> | null> => {
    if (my !== session) return null
    const known = await ensureRecognizer(lang, phrases, onProgress)
    if (my !== session) return null
    await openMic()
    if (my !== session) {
      closeMic() // пока ждали разрешения на микрофон, режим успели выключить
      return null
    }
    handlers = h
    return known
  }
  const run = queue.then(job, job)
  queue = run.catch(() => undefined)
  return run
}

/**
 * Закрывает фразу, которую распознаватель ещё слушает: следующий звук — уже новая фраза.
 * Тишины даём с запасом: 0,6 с не хватало — фраза закрывалась только на следующей карточке.
 */
export function flushVoice(): void {
  if (!live || !ctx) return
  live.rec.acceptWaveform(new Float32Array(Math.round(ctx.sampleRate * 1.2)))
}

/** Есть ли незакрытая фраза с уже узнанными словами (её итог ещё придёт). */
export function hasOpenPhrase(): boolean {
  return lastPartial !== ''
}

function closeMic(): void {
  if (micSource) micSource.disconnect()
  micSource = null
  if (micStream) micStream.getTracks().forEach((t) => t.stop())
  micStream = null
}

/** Выключает микрофон. Движок и модели остаются в памяти — следующий запуск быстрый. */
export function stopVoice(): void {
  session++
  handlers = null
  flushVoice()
  closeMic()
  if (ctx && ctx.state === 'running') void ctx.suspend().catch(() => {})
}
