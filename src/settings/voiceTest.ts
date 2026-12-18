/**
 * Временная проверка голоса (Настройки → «Проверка голоса»): работает ли на этом телефоне
 * встроенное распознавание речи (Web Speech API) и запись с микрофона (MediaRecorder).
 * Нужна, чтобы выбрать, чем делать голосовой режим. Ничего не сохраняет и никуда не шлёт.
 * Убрать, когда способ будет выбран.
 */

type RecognitionAlt = { transcript: string; confidence: number }
type RecognitionEvent = { results: ArrayLike<ArrayLike<RecognitionAlt>> }
type RecognitionError = { error: string; message?: string }
type Recognition = {
  lang: string
  interimResults: boolean
  maxAlternatives: number
  continuous: boolean
  onstart: (() => void) | null
  onaudiostart: (() => void) | null
  onspeechstart: (() => void) | null
  onresult: ((e: RecognitionEvent) => void) | null
  onnomatch: (() => void) | null
  onerror: ((e: RecognitionError) => void) | null
  onend: (() => void) | null
  start(): void
  abort(): void
}
type RecognitionCtor = new () => Recognition

function h<K extends keyof HTMLElementTagNameMap>(tag: K, className?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag)
  if (className) node.className = className
  if (text) node.textContent = text
  return node
}

function recognitionCtor(): RecognitionCtor | undefined {
  const w = window as unknown as { SpeechRecognition?: RecognitionCtor; webkitSpeechRecognition?: RecognitionCtor }
  return w.SpeechRecognition ?? w.webkitSpeechRecognition
}

function iosVersion(): string {
  const m = navigator.userAgent.match(/OS (\d+)_(\d+)(?:_(\d+))? like Mac OS X/)
  return m ? `iOS ${m[1]}.${m[2]}${m[3] ? `.${m[3]}` : ''}` : 'не iPhone (или версия не видна)'
}

function launchMode(): string {
  const tg = (window as unknown as { Telegram?: { WebApp?: { initData?: string } } }).Telegram?.WebApp?.initData
  if (tg) return 'в Telegram'
  const standalone =
    (navigator as unknown as { standalone?: boolean }).standalone === true ||
    window.matchMedia('(display-mode: standalone)').matches
  return standalone ? 'с ярлыка на экране «Домой»' : 'во вкладке браузера'
}

function recorderType(): string {
  if (typeof MediaRecorder === 'undefined') return ''
  const types = ['audio/mp4', 'audio/webm;codecs=opus', 'audio/webm', 'audio/aac']
  return types.find((t) => MediaRecorder.isTypeSupported?.(t)) ?? 'по умолчанию'
}

export function createVoiceTestGroup(): HTMLElement {
  const group = h('details', 'settings-group settings-collapsible voice-test')
  group.open = true
  const summary = h('summary', 'settings-summary')
  summary.append(h('span', 'settings-group-title', '🎙 Проверка голоса'))
  group.append(summary)

  const body = h('div', 'settings-collapsible-body')
  group.append(body)

  const Ctor = recognitionCtor()
  const env = h('p', 'settings-note')
  env.textContent =
    `${iosVersion()} · открыто ${launchMode()} · ` +
    `встроенное распознавание: ${Ctor ? 'есть' : 'нет'} · ` +
    `запись микрофона: ${typeof MediaRecorder !== 'undefined' ? `есть (${recorderType()})` : 'нет'}`

  body.append(
    h(
      'p',
      'settings-note',
      'Перед проверкой закрой приложение полностью и открой снова. Нажимай кнопки по порядку и сделай снимок экрана с результатом.'
    ),
    env
  )

  const verdicts = h('div', 'voice-test-verdicts')
  const log = h('div', 'voice-test-log')
  const audio = h('audio')
  audio.controls = true
  audio.hidden = true
  audio.className = 'voice-test-audio'

  const t0 = performance.now()
  function write(line: string): void {
    const row = h('div', '', `${((performance.now() - t0) / 1000).toFixed(1)} с — ${line}`)
    log.append(row)
    log.scrollTop = log.scrollHeight
  }
  function verdict(ok: boolean, text: string): void {
    verdicts.append(h('div', `voice-test-verdict ${ok ? 'is-ok' : 'is-fail'}`, `${ok ? '✅' : '❌'} ${text}`))
  }

  let busy = false
  function button(label: string, run: (done: () => void) => void): HTMLButtonElement {
    const b = h('button', 'voice-test-btn', label)
    b.type = 'button'
    b.addEventListener('click', () => {
      if (busy) return
      busy = true
      body.classList.add('is-busy')
      run(() => {
        busy = false
        body.classList.remove('is-busy')
      })
    })
    return b
  }

  function speechTest(lang: string, word: string, title: string) {
    return (done: () => void) => {
      if (!Ctor) {
        write(`${title}: встроенного распознавания в этом режиме нет`)
        verdict(false, `${title}: недоступно`)
        done()
        return
      }
      const rec = new Ctor()
      rec.lang = lang
      rec.interimResults = false
      rec.maxAlternatives = 5
      rec.continuous = false
      let heard = ''
      let finished = false
      const finish = (): void => {
        if (finished) return
        finished = true
        clearTimeout(timer)
        if (heard) verdict(true, `${title}: услышал «${heard}»`)
        else verdict(false, `${title}: ничего не вернуло`)
        done()
      }
      rec.onstart = () => write(`${title}: запущено — скажи «${word}»`)
      rec.onaudiostart = () => write('микрофон слушает')
      rec.onspeechstart = () => write('слышу речь')
      rec.onresult = (e) => {
        const alts = Array.from(e.results[0] ?? []).map(
          (a) => `${a.transcript}${a.confidence ? ` (${Math.round(a.confidence * 100)}%)` : ''}`
        )
        heard = alts[0]?.replace(/ \(\d+%\)$/, '') ?? ''
        write(`результат: ${alts.join(' · ') || 'пусто'}`)
      }
      rec.onnomatch = () => write('не разобрал слова')
      rec.onerror = (e) => write(`ошибка: ${e.error}${e.message ? ` — ${e.message}` : ''}`)
      rec.onend = () => {
        write('закончено')
        finish()
      }
      const timer = setTimeout(() => {
        write('10 секунд без результата — останавливаю')
        try {
          rec.abort()
        } catch {
          /* уже остановлено */
        }
        finish()
      }, 10000)
      try {
        rec.start()
      } catch (err) {
        write(`не запустилось: ${(err as Error).message}`)
        finish()
      }
    }
  }

  async function recordTest(done: () => void): Promise<void> {
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === 'undefined') {
      write('запись с микрофона в этом режиме недоступна')
      verdict(false, 'Запись микрофона: недоступна')
      done()
      return
    }
    let stream: MediaStream
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    } catch (err) {
      const e = err as Error
      write(`микрофон не дали: ${e.name} ${e.message}`)
      verdict(false, 'Запись микрофона: доступ не дали')
      done()
      return
    }

    // Пиковая громкость — чтобы отличить настоящую запись от тишины.
    let peak = 0
    let ctx: AudioContext | null = null
    let raf = 0
    try {
      ctx = new AudioContext()
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 1024
      ctx.createMediaStreamSource(stream).connect(analyser)
      const buf = new Float32Array(analyser.fftSize)
      const tick = (): void => {
        analyser.getFloatTimeDomainData(buf)
        for (const v of buf) peak = Math.max(peak, Math.abs(v))
        raf = requestAnimationFrame(tick)
      }
      tick()
    } catch {
      /* без измерителя громкости запись всё равно проверим */
    }

    const type = recorderType()
    const rec = new MediaRecorder(stream, type && type !== 'по умолчанию' ? { mimeType: type } : undefined)
    const chunks: Blob[] = []
    rec.ondataavailable = (e) => {
      if (e.data.size) chunks.push(e.data)
    }
    rec.onstop = () => {
      cancelAnimationFrame(raf)
      void ctx?.close()
      stream.getTracks().forEach((t) => t.stop())
      const blob = new Blob(chunks, { type: rec.mimeType || type })
      const kb = Math.max(1, Math.round(blob.size / 1024))
      const loud = peak > 0.02
      write(`записано ${kb} КБ, формат ${blob.type || 'не указан'}, громкость ${Math.round(peak * 100)}%`)
      audio.src = URL.createObjectURL(blob)
      audio.hidden = false
      verdict(
        blob.size > 0 && loud,
        blob.size > 0
          ? loud
            ? 'Запись микрофона: работает — нажми ▶ и послушай себя'
            : 'Запись микрофона: файл есть, но звук почти не слышен'
          : 'Запись микрофона: пустой файл'
      )
      done()
    }
    rec.start()
    write('пишу 3 секунды — скажи что-нибудь')
    setTimeout(() => rec.stop(), 3000)
  }

  body.append(
    button('1. Распознать по-испански: скажи «hola»', speechTest('es-ES', 'hola', 'Испанский')),
    button('2. Распознать по-русски: скажи «привет»', speechTest('ru-RU', 'привет', 'Русский')),
    button('3. Записать голос 3 секунды', (done) => void recordTest(done)),
    verdicts,
    log,
    audio
  )
  return group
}
