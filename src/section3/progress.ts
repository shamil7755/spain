import { ALL_LESSON_WORDS } from '../section1/lessons'
import { normalizeWord } from '../shared/wordKey'
import { mergeProgress, nextTime, type MergeProgress } from '../shared/progressMerge'

// Только 'know' и 'learn' приходят из UI (кнопка/свайп «повторить» была убрана из интерфейса).
type AttemptKind = 'know' | 'learn'
type CategoryId = 'all' | 'easy' | 'medium' | 'hard' | 'favorites'
export type MasteryCategory = 'easy' | 'medium' | 'hard'

type WordProgress = {
  seen: boolean
  seenCount: number
  knowCount: number
  learnCount: number
  consecutiveKnow: number
  mastered: boolean
  masteryCategory?: MasteryCategory
  wrongBeforeMastery: number
  isFavorite: boolean
  attempts: AttemptKind[]
  /** Отмечено «не знаю» в разделе «Наборы» — слово лежит в списке «Учить». */
  toLearn?: boolean
  /** Когда меняли учебные поля, «избранное» и «Учить» (мс) — для слияния с другими устройствами. */
  u?: number
  fu?: number
  lu?: number
  /** Повторение выученного: когда спросить снова (мс) и на какой ступени интервала слово. */
  due?: number
  step?: number
}

type ProgressState = Record<string, WordProgress>

export type WordCategoryItem = {
  lessonNumber: number
  es: string
  ru: string
  asset?: string
  hint?: string
  key: string
  category: CategoryId
  isFavorite: boolean
}

const STORAGE_KEY = 'mnemonic-progress-v1'

function toWordKey(lessonNumber: number, es: string): string {
  return `${lessonNumber}:${normalizeWord(es)}`
}

// Прогресс живёт только в рамках одной вкладки браузера, поэтому спокойно держим его
// разобранным в памяти и читаем localStorage только один раз за сессию — раньше каждый
// показ или ответ на карточку заново парсил весь JSON.
let cache: ProgressState | null = null

function loadState(): ProgressState {
  if (cache) return cache
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    const parsed = raw ? (JSON.parse(raw) as ProgressState) : {}
    cache = parsed && typeof parsed === 'object' ? parsed : {}
  } catch {
    cache = {}
  }
  return cache
}

type SaveListener = (state: ProgressState) => void

let saveListener: SaveListener | null = null

/** Подписка на сохранение — используется синхронизацией с сервером. */
export function onProgressSaved(listener: SaveListener | null): void {
  saveListener = listener
}

/** Сводит прогресс с сервера с локальным: по каждому слову остаётся более позднее. */
export function hydrateProgress(state: unknown): void {
  if (!state || typeof state !== 'object') return
  cache = mergeProgress(loadState() as unknown as MergeProgress, state) as unknown as ProgressState
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(cache))
  } catch {
    // см. saveState
  }
}

export function snapshotProgress(): ProgressState {
  return loadState()
}

function saveState(state: ProgressState): void {
  cache = state
  saveListener?.(state)
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  } catch {
    // Приватный режим, заполненная квота или заблокированное хранилище (в т.ч. на file://) —
    // прогресс останется доступен из памяти на время сессии, но не переживёт перезагрузку.
  }
}

function ensureWord(state: ProgressState, key: string): WordProgress {
  if (!state[key]) {
    state[key] = {
      seen: false,
      seenCount: 0,
      knowCount: 0,
      learnCount: 0,
      consecutiveKnow: 0,
      mastered: false,
      masteryCategory: undefined,
      wrongBeforeMastery: 0,
      isFavorite: false,
      attempts: [],
    }
  }
  return state[key]
}

/** Учебные поля изменились сейчас. */
function touch(item: WordProgress): void {
  item.u = nextTime(item.u)
}

/** Через сколько дней спросить выученное слово снова: вспомнил — следующая ступень. */
const REVIEW_DAYS = [1, 3, 7, 16, 35]
const DAY_MS = 24 * 60 * 60 * 1000

function schedule(item: WordProgress, step: number): void {
  item.step = Math.min(step, REVIEW_DAYS.length - 1)
  item.due = Date.now() + REVIEW_DAYS[item.step]! * DAY_MS
}

/** Слово пора повторить: срок наступает сегодня (до полуночи) или уже прошёл. */
function isDue(item: WordProgress): boolean {
  if (!item.mastered || item.due === undefined) return false
  return item.due <= new Date().setHours(23, 59, 59, 999)
}

export type WordProgressSnapshot = {
  seenCount: number
  knowCount: number
  learnCount: number
  consecutiveKnow: number
  mastered: boolean
  masteryCategory?: MasteryCategory
}

function toSnapshot(item: WordProgress): WordProgressSnapshot {
  return {
    seenCount: item.seenCount,
    knowCount: item.knowCount,
    learnCount: item.learnCount,
    consecutiveKnow: item.consecutiveKnow,
    mastered: item.mastered,
    masteryCategory: item.masteryCategory,
  }
}

function masteryCategoryByWrongAnswers(wrongBeforeMastery: number): MasteryCategory {
  if (wrongBeforeMastery <= 1) return 'easy'
  if (wrongBeforeMastery <= 3) return 'medium'
  return 'hard'
}

export function markWordSeen(lessonNumber: number, es: string): WordProgressSnapshot {
  const key = toWordKey(lessonNumber, es)
  const state = loadState()
  const item = ensureWord(state, key)
  item.seen = true
  item.seenCount += 1
  touch(item)
  saveState(state)
  return toSnapshot(item)
}

export function recordWordAttempt(
  lessonNumber: number,
  es: string,
  kind: AttemptKind
): WordProgressSnapshot {
  const key = toWordKey(lessonNumber, es)
  const state = loadState()
  const item = ensureWord(state, key)

  // seenCount уже увеличен в markWordSeen при показе этой же карточки — здесь его
  // не трогаем, чтобы не считать один просмотр дважды.
  item.seen = true
  item.attempts.push(kind)
  if (item.attempts.length > 12) {
    item.attempts = item.attempts.slice(-12)
  }

  if (kind === 'know') {
    item.knowCount += 1
    item.consecutiveKnow += 1
  } else {
    item.learnCount += 1
    item.consecutiveKnow = 0
    if (!item.mastered) item.wrongBeforeMastery += 1
  }

  if (!item.mastered && item.consecutiveKnow >= 3) {
    item.mastered = true
    item.masteryCategory = masteryCategoryByWrongAnswers(item.wrongBeforeMastery)
    schedule(item, 0)
    for (const twin of twinKeys(key)) copyMastery(item, ensureWord(state, twin))
  } else if (item.mastered) {
    if (kind === 'learn') schedule(item, 0)
    else if (isDue(item)) schedule(item, (item.step ?? 0) + 1)
  }

  touch(item)
  saveState(state)
  return toSnapshot(item)
}

/**
 * Одно и то же слово есть в нескольких уроках (el amigo, mucho…): выучил в одном — в другом его
 * заново не учить. Слова с разным значением в разных уроках сюда не входят.
 */
const DIFFERENT_MEANING = new Set(['bajo'])
let twins: Map<string, string[]> | null = null

function twinKeys(key: string): string[] {
  if (!twins) {
    twins = new Map()
    const byWord = new Map<string, string[]>()
    for (const lesson of ALL_LESSON_WORDS) {
      for (const group of lesson.groups) {
        for (const w of group.entries) {
          const word = normalizeWord(w.es)
          if (DIFFERENT_MEANING.has(word)) continue
          byWord.set(word, [...(byWord.get(word) ?? []), toWordKey(lesson.lessonNumber, w.es)])
        }
      }
    }
    for (const keys of byWord.values()) {
      const list = [...new Set(keys)]
      if (list.length > 1) for (const k of list) twins.set(k, list.filter((x) => x !== k))
    }
  }
  return twins.get(key) ?? []
}

function copyMastery(from: WordProgress, to: WordProgress): void {
  if (to.mastered) return
  to.mastered = true
  to.masteryCategory = from.masteryCategory
  to.seen = true
  to.due = from.due
  to.step = from.step
  touch(to)
}

function hashOf(s: string): number {
  let h = 0
  for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) >>> 0
  return h
}

/**
 * При запуске: словам, выученным до появления повторения, назначаем срок — вразброс на две
 * недели, а не все разом; выученное слово отмечаем и в других уроках, где его ещё не трогали.
 */
export function prepareReviews(): void {
  const state = loadState()
  let changed = false
  for (const [key, item] of Object.entries(state)) {
    if (!item.mastered) continue
    if (item.due === undefined) {
      item.step = 0
      item.due = Date.now() + (hashOf(key) % 14) * DAY_MS
      changed = true
    }
    for (const twin of twinKeys(key)) {
      if (state[twin]) continue
      copyMastery(item, ensureWord(state, twin))
      changed = true
    }
  }
  if (changed) saveState(state)
}

/** Слова, которые пора повторить, самые просроченные — первыми; одинаковые из разных уроков — один раз. */
export function getDueWords(): WordCategoryItem[] {
  const state = loadState()
  const seen = new Set<string>()
  return getCategoryWords('all')
    .filter((w) => state[w.key] && isDue(state[w.key]!))
    .sort((a, b) => state[a.key]!.due! - state[b.key]!.due!)
    .filter((w) => {
      const word = normalizeWord(w.es)
      if (DIFFERENT_MEANING.has(word)) return true
      if (seen.has(word)) return false
      seen.add(word)
      return true
    })
}

/** На слово уже отвечали — его можно сначала вспоминать, а не показывать перевод сразу. */
export function isWordFamiliar(lessonNumber: number, es: string): boolean {
  const item = loadState()[toWordKey(lessonNumber, es)]
  return Boolean(item && item.knowCount + item.learnCount > 0)
}

function categoryOfProgress(item: WordProgress): CategoryId {
  if (item.mastered) {
    return item.masteryCategory ?? 'easy'
  }
  return 'all'
}

export function getCategoryWords(category: CategoryId): WordCategoryItem[] {
  const state = loadState()
  const out: WordCategoryItem[] = []

  for (const lesson of ALL_LESSON_WORDS) {
    for (const group of lesson.groups) {
      for (const word of group.entries) {
        const key = toWordKey(lesson.lessonNumber, word.es)
        const progress = state[key]
        // Избранное видно и у слова, которое начали учить заново.
        if (!progress || (!progress.seen && !(category === 'favorites' && progress.isFavorite))) continue

        const itemCategory = categoryOfProgress(progress)
        const matchCategory =
          category === 'all'
            ? true
            : category === 'favorites'
              ? progress.isFavorite
              : category === itemCategory
        if (matchCategory) {
          out.push({
            lessonNumber: lesson.lessonNumber,
            es: word.es,
            ru: word.ru,
            asset: word.asset,
            hint: word.hint,
            key,
            category: itemCategory,
            isFavorite: progress.isFavorite,
          })
        }
      }
    }
  }

  return out
}

export function isWordMastered(lessonNumber: number, es: string): boolean {
  const state = loadState()
  const key = toWordKey(lessonNumber, es)
  return Boolean(state[key]?.mastered)
}

export function toggleFavoriteByKey(key: string): boolean {
  const state = loadState()
  const item = ensureWord(state, key)
  item.isFavorite = !item.isFavorite
  item.fu = nextTime(item.fu)
  saveState(state)
  return item.isFavorite
}

export function setFavoriteForKeys(keys: string[], isFavorite: boolean): void {
  const state = loadState()
  for (const key of keys) {
    const item = ensureWord(state, key)
    item.isFavorite = isFavorite
    item.fu = nextTime(item.fu)
  }
  saveState(state)
}

/**
 * Ручной перенос между Легко/Средняя/Сложно (массовое действие в блоке 3). Слово, которое
 * ещё не было освоено (не набрало 3 «знаю» подряд), в эти вкладки иначе не попадает —
 * поэтому перенос принудительно помечает его освоенным, а категория больше не пересчитывается
 * (как и при обычном освоении — `recordWordAttempt` трогает `masteryCategory` только один раз).
 */
export function moveWordsToCategory(keys: string[], category: MasteryCategory): void {
  const state = loadState()
  for (const key of keys) {
    const item = ensureWord(state, key)
    item.mastered = true
    item.masteryCategory = category
    if (item.due === undefined) schedule(item, 0)
    touch(item)
  }
  saveState(state)
}

export function getLessonMasteredCount(lessonNumber: number): { mastered: number; total: number } {
  const lesson = ALL_LESSON_WORDS.find((l) => l.lessonNumber === lessonNumber)
  if (!lesson) return { mastered: 0, total: 0 }

  const state = loadState()
  let total = 0
  let mastered = 0

  for (const group of lesson.groups) {
    for (const word of group.entries) {
      total += 1
      const key = toWordKey(lessonNumber, word.es)
      if (state[key]?.mastered) mastered += 1
    }
  }
  return { mastered, total }
}

export function resetLessonProgress(lessonNumber: number): void {
  const state = loadState()
  const next: ProgressState = {}
  const prefix = `${lessonNumber}:`

  for (const [key, value] of Object.entries(state)) {
    if (!key.startsWith(prefix)) {
      next[key] = value
      continue
    }
    // Обнуляем только учёбу. «Избранное» и список «Учить» — не прогресс урока, они остаются.
    // Запись не удаляем: иначе старый прогресс вернулся бы с сервера или другого телефона.
    const fresh = ensureWord(next, key)
    fresh.isFavorite = value.isFavorite
    if (value.fu) fresh.fu = value.fu
    if (value.toLearn !== undefined) fresh.toLearn = value.toLearn
    if (value.lu) fresh.lu = value.lu
    fresh.u = nextTime(value.u)
  }
  saveState(next)
}

/** Раздел «Наборы»: «не знаю» кладёт слово в список «Учить», «знаю» убирает оттуда. */
export function setWordToLearn(lessonNumber: number, es: string, toLearn: boolean): void {
  const state = loadState()
  const item = ensureWord(state, toWordKey(lessonNumber, es))
  item.toLearn = toLearn
  item.lu = nextTime(item.lu)
  saveState(state)
}

export function isWordToLearn(lessonNumber: number, es: string): boolean {
  return Boolean(loadState()[toWordKey(lessonNumber, es)]?.toLearn)
}

/** Слова списка «Учить» в порядке уроков. */
export function getToLearnWords(): { lessonNumber: number; es: string; ru: string; asset?: string; hint?: string }[] {
  const state = loadState()
  const out: { lessonNumber: number; es: string; ru: string; asset?: string; hint?: string }[] = []
  for (const lesson of ALL_LESSON_WORDS) {
    for (const group of lesson.groups) {
      for (const w of group.entries) {
        if (state[toWordKey(lesson.lessonNumber, w.es)]?.toLearn) {
          out.push({ lessonNumber: lesson.lessonNumber, es: w.es, ru: w.ru, asset: w.asset, hint: w.hint })
        }
      }
    }
  }
  return out
}
