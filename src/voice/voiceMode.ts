/**
 * Голосовой режим: кнопка 🎙 и строка состояния. Общий для урока (карточки) и «Наборов» (таблица).
 *
 * Первое нажатие — отвечать по-испански, второе — по-русски, третье — выключить.
 * Пока режим включён, микрофон слушает без остановок: правильное слово — как «знаю»,
 * неправильное — «не то, попробуй ещё раз», вторая ошибка подряд — как «учить». Что значат
 * «знаю» и «учить» и какое слово проверять дальше, решает хозяин — урок или таблица.
 * Режим выключается кнопкой, уходом с экрана (хозяина убрали со страницы) или из приложения.
 *
 * Распознавание — прямо в телефоне (engine.ts); слушает только слова текущего урока или списка.
 */
import { setIconText } from '../shared/icons'
import { answerVariants, heardOneOf, normVoice } from './answers'
import {
  flushVoice,
  startVoice,
  stopVoice,
  unlockVoiceAudio,
  voiceEpoch,
  voiceUnsupportedReason,
  type Hearing,
  type LoadProgress,
  type VoiceLang,
} from './engine'
import { isCardAudioPlaying } from '../section1/cardAudio'

export type VoiceCard = { es: string; ru: string }
export type VoiceAction = 'know' | 'learn'
export type VoiceState = 'off' | VoiceLang

export type VoiceModeHost = {
  /** Экран режима: его убрали со страницы — микрофон выключается. */
  root: HTMLElement
  /** Слово, которое сейчас проверяем; null — слова кончились (режим выключится сам). */
  currentCard(): VoiceCard | null
  /** Все слова экрана — из них собирается словарь распознавателя. */
  allCards(): VoiceCard[]
  /** Ответ уже принят и слово меняется — в это время не слушаем. */
  isBusy(): boolean
  answer(action: VoiceAction): void
  /** Режим включили (язык) или выключили. */
  onModeChange?(state: VoiceState): void
  /** Первая ошибка на слове (вторая сразу приходит как answer('learn')). */
  onMiss?(): void
  /** Что написать, когда слова кончились; null — просто выключиться. */
  finishedText?(): string | null
  /** Текст второй ошибки; what — «услышанное» в кавычках или «не то слово». */
  learnText?(what: string, card: VoiceCard, lang: VoiceLang): string
}

export type VoiceModeOptions = {
  buttonClass: string
  statusClass: string
  /** Кнопка «Стоп» в строке состояния — в длинной таблице кнопка 🎙 уезжает вверх. */
  stopInStatus?: boolean
  /** Сколько держать «✓ …» и «✕ … вторая ошибка», если следующее слово открылось раньше. */
  holdOkMs?: number
  holdBadMs?: number
}

export type VoiceMode = {
  button: HTMLButtonElement
  status: HTMLElement
  state(): VoiceState
  /** Показано новое слово (или экран без слов). */
  onCardShown(): void
  /** На слово ответили кнопкой: закрываем фразу, до следующего слова не слушаем. */
  onAnswered(): void
  /** Слова экрана поменялись (другой урок) — пересобрать словарь распознавателя. */
  reload(): void
  stop(): void
}

/** Сколько ошибок подряд — и слово уходит в «учить». */
const MAX_WRONG = 2
/** Фраза короче — это стук или шорох, а не ответ: попыткой не считаем. */
const MIN_VOICE_MS = 250
/** После записи слова ещё немного не слушаем — хвост эха. */
const AFTER_AUDIO_MS = 300
/** Сообщение при выключенном режиме (готово, ошибка) само прячется через это время. */
const IDLE_MESSAGE_MS = 8000

const LANG_NAME: Record<VoiceLang, string> = { es: 'испанская', ru: 'русская' }
const SAY: Record<VoiceLang, string> = { es: 'Говори по-испански', ru: 'Говори по-русски' }

function span(className: string): HTMLSpanElement {
  const s = document.createElement('span')
  s.className = className
  return s
}

export function createVoiceMode(host: VoiceModeHost, options: VoiceModeOptions): VoiceMode {
  const holdOkMs = options.holdOkMs ?? 700
  const holdBadMs = options.holdBadMs ?? 1100
  let mode: VoiceState = 'off'
  let ready = false
  /** Номер запуска: ответы от прежнего запуска (до смены языка) отбрасываются. */
  let gen = 0
  /** Фразы, которые знает модель (нормализованные). */
  let known = new Set<string>()
  /** Правильные ответы на текущее слово (нормализованные). */
  let targets: string[] = []
  let wrong = 0
  let answered = false
  let lastAudioAt = 0
  /** Номер звука текущего слова: догадки по звуку, записанному раньше, к этому слову не относятся. */
  let cardEpoch = 0
  /** До какого времени показываем результат прошлого слова. */
  let resultUntil = 0
  /** Номер последнего сообщения — отложенная подсказка не затрёт более новое. */
  let msgSeq = 0

  const button = document.createElement('button')
  button.type = 'button'
  button.className = options.buttonClass

  const status = document.createElement('div')
  status.className = options.statusClass
  status.hidden = true
  status.setAttribute('aria-live', 'polite')
  const statusText = span('voice-status__text')
  const statusHeard = span('voice-status__heard')
  const progress = span('voice-status__progress')
  progress.hidden = true
  const progressFill = document.createElement('i')
  progress.appendChild(progressFill)
  status.append(statusText, statusHeard, progress)

  let stopBtn: HTMLButtonElement | null = null
  if (options.stopInStatus) {
    stopBtn = document.createElement('button')
    stopBtn.type = 'button'
    stopBtn.className = 'voice-status__stop'
    stopBtn.textContent = 'Стоп'
    stopBtn.addEventListener('click', () => stop())
    status.append(stopBtn)
  }

  function syncButton(): void {
    setIconText(button, 'mic', mode === 'off' ? '' : mode === 'es' ? 'ES' : 'RU')
    button.setAttribute('aria-pressed', String(mode !== 'off'))
    button.setAttribute(
      'aria-label',
      mode === 'off'
        ? 'Голосовой режим: включить, отвечать по-испански'
        : mode === 'es'
          ? 'Голосовой режим по-испански: нажми — отвечать по-русски'
          : 'Голосовой режим по-русски: нажми — выключить'
    )
    button.classList.toggle('is-listening', mode !== 'off' && ready)
    if (stopBtn) stopBtn.hidden = mode === 'off'
  }
  syncButton()

  type Tone = 'listen' | 'wait' | 'ok' | 'bad' | 'warn'
  function show(text: string, tone: Tone, heard = ''): void {
    msgSeq++
    status.hidden = false
    status.dataset.tone = tone
    statusText.textContent = text
    statusHeard.textContent = heard
    if (tone !== 'wait') progress.hidden = true
  }

  /** Сообщение, когда режим уже выключен: висит недолго и прячется само. */
  function showIdle(text: string, tone: Tone): void {
    show(text, tone)
    const seq = msgSeq
    setTimeout(() => {
      if (seq === msgSeq && mode === 'off') status.hidden = true
    }, IDLE_MESSAGE_MS)
  }

  function showProgress(lang: VoiceLang, p: LoadProgress): void {
    if (p.stage === 'download') {
      const mb = (n: number) => (n / 1e6).toFixed(0)
      show(`Скачиваю ${LANG_NAME[lang]} модель: ${mb(p.got)} из ${mb(p.total)} МБ (один раз)`, 'wait')
      progress.hidden = false
      progressFill.style.width = Math.round((p.got / p.total) * 100) + '%'
    } else {
      show('Загружаю распознавание…', 'wait')
      progress.hidden = true
    }
  }

  function collectPhrases(lang: VoiceLang): string[] {
    const all = new Set<string>()
    for (const card of host.allCards()) {
      for (const v of answerVariants(lang === 'es' ? card.es : card.ru, lang)) all.add(v)
    }
    return [...all]
  }

  function canListenNow(): Hearing {
    if (!host.root.isConnected) {
      // Экран закрыли (вышли из урока, сменили вкладку) — микрофон больше не нужен.
      queueMicrotask(stop)
      return 'no'
    }
    if (isCardAudioPlaying()) {
      lastAudioAt = performance.now()
      return 'no'
    }
    if (performance.now() - lastAudioAt < AFTER_AUDIO_MS) return 'no'
    // Ответ принят, слово меняется: не слушаем, но звук придерживаем — человек может начать
    // следующее слово чуть раньше, чем оно появится, и тогда без начала короткое слово
    // («что», «qué») не узнаётся.
    if (answered || host.isBusy()) return 'hold'
    if (targets.length === 0 || !host.currentCard()) return 'no'
    return 'yes'
  }

  function prepareCard(): void {
    wrong = 0
    answered = false
    targets = []
    if (mode === 'off') return
    const card = host.currentCard()
    if (!card) {
      // Слова кончились — слушать больше нечего.
      const text = host.finishedText?.() ?? null
      stop()
      if (text) showIdle(text, 'ok')
      return
    }
    targets = answerVariants(mode === 'es' ? card.es : card.ru, mode)
      .map(normVoice)
      .filter((v) => known.has(v))
    if (!ready) return
    // Всё, что сказано до этой минуты, — про прошлое слово: закрываем фразу.
    flushVoice()
    cardEpoch = voiceEpoch()
    const lang = mode
    const say = (): void => {
      if (!targets.length) show('Это слово голосом не проверить — ответь кнопкой', 'warn')
      else show(SAY[lang], 'listen')
    }
    const wait = resultUntil - performance.now()
    if (wait <= 0) return say()
    const seq = msgSeq
    setTimeout(() => {
      if (seq === msgSeq && mode === lang && !answered) say()
    }, wait)
  }

  function onHeard(text: string, final: boolean, epoch: number, voicedMs = 0): void {
    if (!ready || answered || !targets.length || mode === 'off') return
    // Конец фразы, начатой ещё на прошлом слове: не засчитываем и ошибкой не считаем.
    if (epoch < cardEpoch) return
    const shown = text === '[unk]' ? '' : text.replace(/\[unk\]/g, '…').trim()
    if (heardOneOf(text, targets)) {
      answered = true
      flushVoice()
      show('✓ ' + shown, 'ok')
      resultUntil = performance.now() + holdOkMs
      host.answer('know')
      return
    }
    if (!final) {
      if (shown) show(SAY[mode], 'listen', '… ' + shown)
      return
    }
    if (voicedMs < MIN_VOICE_MS) return
    wrong++
    const what = shown ? `«${shown}»` : 'не то слово'
    if (wrong >= MAX_WRONG) {
      answered = true
      flushVoice()
      const card = host.currentCard()
      show(
        card && host.learnText ? host.learnText(what, card, mode) : `✕ ${what} — вторая ошибка, слово в «учить»`,
        'bad'
      )
      resultUntil = performance.now() + holdBadMs
      host.answer('learn')
      return
    }
    host.onMiss?.()
    show(`✕ Услышал ${what} — попробуй ещё раз`, 'bad')
  }

  function start(lang: VoiceLang, reloading = false): void {
    mode = lang
    ready = false
    const my = ++gen
    syncButton()
    show(reloading ? 'Готовлю слова…' : 'Включаю микрофон…', 'wait')
    startVoice(
      lang,
      collectPhrases(lang),
      {
        canHear: () => (my === gen && ready ? canListenNow() : 'no'),
        onPartial: (text, epoch) => my === gen && onHeard(text, false, epoch),
        onFinal: (text, voicedMs, epoch) => my === gen && onHeard(text, true, epoch, voicedMs),
      },
      (p) => my === gen && showProgress(lang, p)
    )
      .then((set) => {
        if (my !== gen || !set) return
        known = new Set([...set].map(normVoice))
        ready = true
        syncButton()
        prepareCard()
      })
      .catch((e: unknown) => {
        if (my !== gen) return
        stop()
        const msg = e instanceof Error ? e.message : String(e)
        const denied = /denied|not allowed|permission/i.test(msg)
        showIdle(
          denied ? 'Нет доступа к микрофону — разреши его в настройках' : 'Не получилось включить голосовой режим: ' + msg,
          'warn'
        )
      })
  }

  function stop(): void {
    if (mode === 'off') return
    mode = 'off'
    ready = false
    gen++
    targets = []
    stopVoice()
    syncButton()
    status.hidden = true
    document.removeEventListener('visibilitychange', onVisibility)
    host.onModeChange?.('off')
  }

  // Ушли из приложения (свернули, заблокировали экран) — iOS всё равно отберёт микрофон.
  function onVisibility(): void {
    if (document.hidden) stop()
  }

  button.addEventListener('click', () => {
    const next: VoiceState = mode === 'off' ? 'es' : mode === 'es' ? 'ru' : 'off'
    if (next === 'off') {
      stop()
      return
    }
    const why = voiceUnsupportedReason()
    if (why) {
      showIdle(why, 'warn')
      return
    }
    unlockVoiceAudio() // строго до первого await — иначе iOS не даст звук
    document.addEventListener('visibilitychange', onVisibility)
    start(next)
    host.onModeChange?.(next)
  })

  return {
    button,
    status,
    state: () => mode,
    onCardShown: prepareCard,
    onAnswered(): void {
      if (answered || mode === 'off') return
      answered = true
      flushVoice()
    },
    reload(): void {
      if (mode !== 'off') start(mode, true)
    },
    stop,
  }
}
