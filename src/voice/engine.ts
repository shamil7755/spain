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

/**
 * Отдавать ли звук распознавателю: 'yes' — слушаем; 'hold' — пока нет (ответ принят, карточка
 * меняется), но звук придерживаем: если человек начал следующее слово чуть раньше, его начало
 * не потеряется; 'no' — звук выбрасываем (играет запись слова, режим выключен).
 */
export type Hearing = 'yes' | 'hold' | 'no'

/**
 * epoch — к какому слову относится звук: номер растёт с каждым закрытием фразы (flushVoice).
 * Догадки по звуку, записанному до смены слова, приходят со старым номером.
 */
export type VoiceHandlers = {
  canHear(): Hearing
  onPartial(text: string, epoch: number): void
  /** voicedMs — сколько в этой фразе было голоса: короткий стук или шорох попыткой не считаем. */
  onFinal(text: string, voicedMs: number, epoch: number): void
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
  resetFeed()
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
 * (так было в WebKit). А короткое слово («где», «qué») часто видно только в итоге — оно
 * пропадало. Поэтому звук отдаём по очереди: следующий кусок — только когда пришёл ответ
 * на прошлый (на каждый кусок распознаватель отвечает ровно одним событием), и строку никто
 * не успевает переписать. Если итог всё же пришёл без текста — берём последнюю догадку.
 */
let lastPartial = ''
/** Сколько голоса в отданном распознавателю звуке текущей фразы. */
let voicedMs = 0

/** loud — в каких долях куска (см. PARTS) был голос, по биту на долю. */
type Piece = { buf: Float32Array; voicedMs: number; loud?: number; alone?: boolean; epoch?: number }
/** Звук, который ждёт очереди к распознавателю. */
let backlog: Piece[] = []
/** Когда отдан кусок, ответа на который ещё нет; 0 — ничего не ждём. */
let sentAt = 0
/** Номер слова для звука, который идёт в очередь сейчас (см. VoiceHandlers). */
let epoch = 0
/** Номер слова у куска, ответа на который ждём. */
let flightEpoch = 0
/** После последнего закрытия фразы распознавателю уже отдавали звук. */
let fedSinceFlush = false
/** Ответ так и не пришёл — отдаём дальше: зависнуть хуже, чем потерять один итог. */
const REPLY_TIMEOUT_MS = 1000
/** Телефон был занят и звук накопился — отдаём до стольких кусков разом, чтобы догнать. */
const MAX_BATCH = 4

function pump(): void {
  const l = live
  if (!l || l.dead || !backlog.length) return
  if (sentAt && performance.now() - sentAt < REPLY_TIMEOUT_MS) return
  // Склеиваем, только если отстали; «тишину в конце фразы» (alone) — всегда отдельно:
  // в одном куске с новым словом она не закроет прошлую фразу.
  let n = 1
  if (!backlog[0]!.alone && backlog.length > 2) {
    while (n < MAX_BATCH && n < backlog.length && !backlog[n]!.alone) n++
  }
  const batch = backlog.splice(0, n)
  let data = batch[0]!.buf
  if (n > 1) {
    data = new Float32Array(batch.reduce((s, p) => s + p.buf.length, 0))
    let off = 0
    for (const p of batch) {
      data.set(p.buf, off)
      off += p.buf.length
    }
  }
  for (const p of batch) voicedMs += p.voicedMs
  sentAt = performance.now()
  flightEpoch = batch[0]!.epoch ?? epoch
  l.rec.acceptWaveform(data)
}

function feed(piece: Piece): void {
  piece.epoch = epoch
  if (!piece.alone) fedSinceFlush = true
  backlog.push(piece)
  pump()
}

function resetFeed(): void {
  backlog = []
  sentAt = 0
  fedSinceFlush = false
  lastPartial = ''
  voicedMs = 0
}

function onResult(detail: unknown, final: boolean, ep: number): void {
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
    if (text) handlers?.onFinal(text, voiced, ep)
    return
  }
  if (text && text !== lastPartial) {
    lastPartial = text
    handlers?.onPartial(text, ep)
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
  const onEvent = (ev: Event, final: boolean): void => {
    if (entry.dead) return
    sentAt = 0
    onResult((ev as CustomEvent).detail, final, flightEpoch)
    pump()
  }
  rec.addEventListener('partialResult', (ev) => onEvent(ev, false))
  rec.addEventListener('result', (ev) => onEvent(ev, true))
  live = entry
  resetFeed()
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

/** Голос ищем долями куска: 4 доли по 512 отсчётов ≈ 11 мс — паузу между словами видно точно. */
const PARTS = 4

/** Кто ждёт, когда с микрофона пойдёт звук (см. waitForAudio). */
let audioWaiters: Array<() => void> = []

/** Ждём n кусков звука с микрофона (но не дольше ms): «Говори» — только когда звук уже идёт. */
function waitForAudio(n: number, ms: number): Promise<void> {
  return new Promise((resolve) => {
    let left = n
    const timer = setTimeout(done, ms)
    function tick(): void {
      if (--left <= 0) done()
      else audioWaiters.push(tick)
    }
    function done(): void {
      clearTimeout(timer)
      audioWaiters = audioWaiters.filter((f) => f !== tick)
      resolve()
    }
    audioWaiters.push(tick)
  })
}

function onChunk(buf: Float32Array): void {
  if (audioWaiters.length) {
    const waiters = audioWaiters
    audioWaiters = []
    for (const f of waiters) f()
  }
  const partLen = buf.length / PARTS
  let sum = 0
  let loud = 0
  let voicedParts = 0
  for (let k = 0; k < PARTS; k++) {
    let part = 0
    for (let i = k * partLen; i < (k + 1) * partLen; i++) part += buf[i]! * buf[i]!
    sum += part
    if (Math.sqrt(part / partLen) > threshold) {
      loud |= 1 << k
      voicedParts++
    }
  }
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
  const piece: Piece = { buf, voicedMs: voicedParts * partMs(partLen), loud }
  const gate: Hearing = live && handlers ? handlers.canHear() : 'no'
  if (gate === 'yes') {
    if (!hearing) {
      hearing = true
      for (const p of phraseStart(held)) feed(p)
      held = []
    }
    feed(piece)
    return
  }
  hearing = false
  if (gate === 'hold') {
    held.push(piece)
    if (held.length > HELD_MAX) held.shift()
  } else held = []
}

/** Звук, пока не слушаем ('hold'): последняя ≈ 1 с. */
let held: Piece[] = []
const HELD_MAX = 24
let hearing = false

function partMs(partLen: number): number {
  return (partLen / audio().sampleRate) * 1000
}

/** Пауза между словами — столько тихих долей подряд (≈ 85 мс): короче бывает внутри слова. */
const GAP_PARTS = 8

/**
 * Из придержанного звука — только последнее слово, если перед ним была пауза: от последней
 * тихой доли перед словом и до конца. Тишина после слова не мешает — человек мог успеть сказать
 * его целиком, пока карточка менялась. Паузы перед словом нет — значит, человек говорил с самого
 * начала: это хвост прошлого слова, его распознавателю не отдаём.
 */
function phraseStart(list: Piece[]): Piece[] {
  let stage: 'after' | 'word' | 'gap' = 'after'
  let run = 0
  let endI = 0
  let endK = 0
  for (let i = list.length - 1; i >= 0; i--) {
    const loud = list[i]!.loud ?? 0
    for (let k = PARTS - 1; k >= 0; k--) {
      const isLoud = (loud & (1 << k)) !== 0
      if (stage === 'after') {
        if (isLoud) stage = 'word'
      } else if (stage === 'word') {
        if (!isLoud) {
          stage = 'gap'
          run = 1
          endI = i
          endK = k
        }
      } else if (isLoud) {
        stage = 'word' // короткая тишина внутри слова — слово начинается ещё раньше
      } else if (++run >= GAP_PARTS) {
        const first = list[endI]!
        const firstLoud = (first.loud ?? 0) >> endK
        const partLen = first.buf.length / PARTS
        let voiced = 0
        for (let b = firstLoud; b; b >>= 1) voiced += b & 1
        const head: Piece = { buf: first.buf.subarray(endK * partLen), voicedMs: voiced * partMs(partLen), loud: firstLoud }
        return [head, ...list.slice(endI + 1)]
      }
    }
  }
  return []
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
    // iPhone начинает отдавать звук с микрофона не сразу: если сказать слово раньше,
    // его начало пропадёт. Поэтому «Говори» — только когда звук уже пошёл.
    await waitForAudio(3, 1500)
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
 * Закрывает фразу, которую распознаватель ещё слушает: следующий звук — уже новая фраза
 * и следующее слово (номер epoch растёт). Тишины даём с запасом: 0,6 с не хватало — фраза
 * закрывалась только на следующей карточке.
 */
export function flushVoice(): void {
  if (!live || !ctx || !fedSinceFlush) return
  feed({ buf: new Float32Array(Math.round(ctx.sampleRate * 1.2)), voicedMs: 0, alone: true })
  fedSinceFlush = false
  epoch++
}

/** Номер слова для звука, который приходит сейчас: догадки с меньшим номером — про прошлое слово. */
export function voiceEpoch(): number {
  return epoch
}

function closeMic(): void {
  if (micSource) micSource.disconnect()
  micSource = null
  if (micStream) micStream.getTracks().forEach((t) => t.stop())
  micStream = null
}

const beforeSuspend: Array<() => void> = []
/** fn — перед тем как звук голосового режима ставится на паузу (микрофон выключили). */
export function onVoiceStop(fn: () => void): void {
  beforeSuspend.push(fn)
}

/** Выключает микрофон. Движок и модели остаются в памяти — следующий запуск быстрый. */
export function stopVoice(): void {
  session++
  handlers = null
  flushVoice()
  closeMic()
  // Звук через AudioContext (playback.ts) обрываем сразу: иначе на паузе он «замерзает»,
  // доигрывает при следующем включении, и всё это время голосовой режим не слушает.
  for (const fn of beforeSuspend) fn()
  if (ctx && ctx.state === 'running') void ctx.suspend().catch(() => {})
}

