/**
 * Голосовой режим урока: кнопка 🎙 в верхнем ряду карточки.
 *
 * Первое нажатие — отвечать по-испански, второе — по-русски, третье — выключить.
 * Пока режим включён, микрофон слушает без остановок: правильное слово — как кнопка «знаю»
 * (карточка сама листается дальше), неправильное — подсказка «не то», вторая ошибка подряд —
 * как кнопка «учить». Режим выключается кнопкой, выходом из урока или уходом из приложения.
 *
 * Распознавание — прямо в телефоне (src/voice/engine.ts); слушает только слова этого урока.
 */
import { answerVariants, heardOneOf, normVoice } from '../voice/answers'
import {
  flushVoice,
  hasOpenPhrase,
  startVoice,
  stopVoice,
  unlockVoiceAudio,
  voiceUnsupportedReason,
  type LoadProgress,
  type VoiceLang,
} from '../voice/engine'
import { isCardAudioPlaying } from './cardAudio'

export type VoiceCard = { es: string; ru: string }

export type VoiceModeHost = {
  root: HTMLElement
  /** Карточка, на которую сейчас можно ответить; null — экран «урок завершён» или пусто. */
  currentCard(): VoiceCard | null
  /** Все карточки сессии — из них собирается словарь распознавателя. */
  allCards(): VoiceCard[]
  /** Ответ уже дан и карточка меняется — в это время не слушаем. */
  isBusy(): boolean
  answer(action: 'know' | 'learn'): void
}

export type VoiceMode = {
  button: HTMLButtonElement
  status: HTMLElement
  /** Показана новая карточка (или экран без карточки). */
  onCardShown(): void
  /** На карточку ответили (кнопкой или голосом): закрываем фразу, до следующей карточки не слушаем. */
  onAnswered(): void
  stop(): void
}

type Mode = 'off' | VoiceLang

/** Сколько ошибок подряд — и слово уходит в «учить». */
const MAX_WRONG = 2
/** Фраза короче — это стук или шорох, а не ответ: попыткой не считаем. */
const MIN_VOICE_MS = 250
/** После записи слова ещё немного не слушаем — хвост эха. */
const AFTER_AUDIO_MS = 300
/** Сколько держать «✓ …» / «✕ …», если следующая карточка открылась сразу. */
const RESULT_HOLD_MS = 1100

const LANG_NAME: Record<VoiceLang, string> = { es: 'испанская', ru: 'русская' }
const SAY: Record<VoiceLang, string> = { es: 'Говори по-испански', ru: 'Говори по-русски' }

export function createVoiceMode(host: VoiceModeHost): VoiceMode {
  let mode: Mode = 'off'
  let ready = false
  /** Номер запуска: ответы от прежнего запуска (до смены языка) отбрасываются. */
  let gen = 0
  /** Фразы, которые знает модель (нормализованные). */
  let known = new Set<string>()
  /** Правильные ответы на текущую карточку (нормализованные). */
  let targets: string[] = []
  let wrong = 0
  let answered = false
  let lastAudioAt = 0
  /** Итог прошлой фразы ещё не пришёл — он к этой карточке не относится. */
  let skipTail = false
  /** До какого времени показываем результат прошлой карточки. */
  let resultUntil = 0
  /** Номер последнего сообщения — отложенная подсказка не затрёт более новое. */
  let msgSeq = 0

  const button = document.createElement('button')
  button.type = 'button'
  button.className = 'lesson-study-vis-toggle lesson-study-voice-toggle'

  const status = document.createElement('div')
  status.className = 'lesson-study-voice'
  status.hidden = true
  status.setAttribute('aria-live', 'polite')
  const statusText = document.createElement('span')
  statusText.className = 'lesson-study-voice__text'
  const statusHeard = document.createElement('span')
  statusHeard.className = 'lesson-study-voice__heard'
  const progress = document.createElement('span')
  progress.className = 'lesson-study-voice__progress'
  progress.hidden = true
  const progressFill = document.createElement('i')
  progress.appendChild(progressFill)
  status.append(statusText, statusHeard, progress)

  function syncButton(): void {
    button.textContent = mode === 'off' ? '🎙' : mode === 'es' ? '🎙 ES' : '🎙 RU'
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

  function canListenNow(): boolean {
    if (!host.root.isConnected) {
      // Урок закрыли (или открыли заново) — микрофон больше не нужен.
      queueMicrotask(stop)
      return false
    }
    if (answered || targets.length === 0 || host.isBusy() || !host.currentCard()) return false
    if (isCardAudioPlaying()) {
      lastAudioAt = performance.now()
      return false
    }
    return performance.now() - lastAudioAt >= AFTER_AUDIO_MS
  }

  function prepareCard(): void {
    wrong = 0
    answered = false
    targets = []
    if (mode === 'off') return
    const card = host.currentCard()
    if (!card) {
      // Урок закончился — слушать больше нечего.
      stop()
      return
    }
    targets = answerVariants(mode === 'es' ? card.es : card.ru, mode)
      .map(normVoice)
      .filter((v) => known.has(v))
    if (!ready) return
    skipTail = hasOpenPhrase()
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

  function onHeard(text: string, final: boolean, voicedMs = 0): void {
    if (!ready || answered || !targets.length || mode === 'off') return
    const shown = text === '[unk]' ? '' : text.replace(/\[unk\]/g, '…').trim()
    if (heardOneOf(text, targets)) {
      answered = true
      flushVoice()
      show('✓ ' + shown, 'ok')
      resultUntil = performance.now() + RESULT_HOLD_MS
      host.answer('know')
      return
    }
    if (skipTail) {
      // Конец фразы, начатой ещё на прошлой карточке: не показываем и ошибкой не считаем.
      if (final) skipTail = false
      return
    }
    if (!final) {
      if (shown) show(SAY[mode as VoiceLang], 'listen', '… ' + shown)
      return
    }
    if (voicedMs < MIN_VOICE_MS) return
    wrong++
    const what = shown ? `«${shown}»` : 'не то слово'
    if (wrong >= MAX_WRONG) {
      answered = true
      flushVoice()
      show(`✕ ${what} — вторая ошибка, слово в «учить»`, 'bad')
      resultUntil = performance.now() + RESULT_HOLD_MS
      host.answer('learn')
      return
    }
    show(`✕ Услышал ${what} — попробуй ещё раз`, 'bad')
  }

  function start(lang: VoiceLang): void {
    mode = lang
    ready = false
    const my = ++gen
    syncButton()
    show('Включаю микрофон…', 'wait')
    startVoice(
      lang,
      collectPhrases(lang),
      {
        canHear: () => my === gen && ready && canListenNow(),
        onPartial: (text) => my === gen && onHeard(text, false),
        onFinal: (text, voicedMs) => my === gen && onHeard(text, true, voicedMs),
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
        show(denied ? 'Нет доступа к микрофону — разреши его в настройках' : 'Не получилось включить голосовой режим: ' + msg, 'warn')
      })
  }

  function stop(): void {
    if (mode === 'off' && !ready) return
    mode = 'off'
    ready = false
    gen++
    targets = []
    stopVoice()
    syncButton()
    status.hidden = true
    document.removeEventListener('visibilitychange', onVisibility)
  }

  // Ушли из приложения (свернули, заблокировали экран) — iOS всё равно отберёт микрофон.
  function onVisibility(): void {
    if (document.hidden) stop()
  }

  button.addEventListener('click', () => {
    const next: Mode = mode === 'off' ? 'es' : mode === 'es' ? 'ru' : 'off'
    if (next === 'off') {
      stop()
      return
    }
    const why = voiceUnsupportedReason()
    if (why) {
      show(why, 'warn')
      return
    }
    unlockVoiceAudio() // строго до первого await — иначе iOS не даст звук
    document.addEventListener('visibilitychange', onVisibility)
    start(next)
  })

  return {
    button,
    status,
    onCardShown: prepareCard,
    onAnswered(): void {
      if (answered || mode === 'off') return
      answered = true
      flushVoice()
    },
    stop,
  }
}
