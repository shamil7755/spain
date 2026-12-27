import { existsSync, mkdirSync, readFileSync, writeFileSync, renameSync, readdirSync, copyFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { join, dirname } from 'node:path'

import { clampTime, mergePasses, mergePractice, mergePrefs, mergeProgress } from '../../src/shared/progressMerge.ts'

/**
 * Простое файловое хранилище на JSON. Данные лежат вне git-репозитория,
 * чтобы `git pull` на сервере никогда не затирал пользователей и прогресс.
 */

const DATA_DIR = process.env.DATA_DIR || '/mnt/different-project/mnemo-data'

function ensureDir(dir) {
  if (!existsSync(dir)) mkdirSync(dir, { recursive: true, mode: 0o700 })
}

/**
 * Файла нет — отдаём запасное значение. А повреждённый файл — это ошибка: если принять его за
 * пустой, следующая запись сотрёт всех пользователей или весь прогресс. Битый файл копируем
 * рядом (*.broken), запрос заканчивается ошибкой 500.
 */
function readJson(path, fallback) {
  if (!existsSync(path)) return fallback
  const text = readFileSync(path, 'utf8')
  try {
    return JSON.parse(text)
  } catch {
    if (!existsSync(`${path}.broken`)) copyFileSync(path, `${path}.broken`)
    throw new Error(`повреждён файл ${path}`)
  }
}

/** Пишем через временный файл: обрыв на середине не оставит битый JSON. */
function writeJson(path, value) {
  ensureDir(dirname(path))
  const tmp = `${path}.tmp`
  writeFileSync(tmp, JSON.stringify(value), { encoding: 'utf8', mode: 0o600 })
  renameSync(tmp, path)
}

const paths = {
  allowedUsers: () => join(DATA_DIR, 'allowed_users.json'),
  passwords: () => join(DATA_DIR, 'passwords.json'),
  sessions: () => join(DATA_DIR, 'sessions.json'),
  progress: (userId) => join(DATA_DIR, 'progress', `${userId}.json`),
  practice: (userId, lesson) => join(DATA_DIR, 'practice', userId, `${lesson}.json`),
}

export function getDataDir() {
  return DATA_DIR
}

// --- Пользователи ---

export function listAllowedUsers() {
  return readJson(paths.allowedUsers(), {})
}

export function isAllowed(userId) {
  return Boolean(listAllowedUsers()[userId])
}

export function getUser(userId) {
  return listAllowedUsers()[userId] ?? null
}

export function allowUser(userId, profile) {
  const users = listAllowedUsers()
  users[userId] = {
    ...users[userId],
    ...profile,
    userId,
    addedAt: users[userId]?.addedAt ?? new Date().toISOString(),
    lastSeenAt: new Date().toISOString(),
  }
  writeJson(paths.allowedUsers(), users)
  return users[userId]
}

export function touchUser(userId, profile) {
  const users = listAllowedUsers()
  if (!users[userId]) return null
  users[userId] = { ...users[userId], ...profile, lastSeenAt: new Date().toISOString() }
  writeJson(paths.allowedUsers(), users)
  return users[userId]
}

export function revokeUser(userId) {
  const users = listAllowedUsers()
  if (!users[userId]) return false
  delete users[userId]
  writeJson(paths.allowedUsers(), users)

  const sessions = readJson(paths.sessions(), {})
  for (const [token, session] of Object.entries(sessions)) {
    if (session.userId === userId) delete sessions[token]
  }
  writeJson(paths.sessions(), sessions)

  // Выданный, но не введённый пароль вернул бы доступ — убираем и его.
  const passwords = readJson(paths.passwords(), {})
  for (const [code, entry] of Object.entries(passwords)) {
    if (entry.userId === userId) delete passwords[code]
  }
  writeJson(paths.passwords(), passwords)
  return true
}

// --- Одноразовые пароли ---

const PASSWORD_TTL_MS = 30 * 60 * 1000

export function createPassword(code, tgChatId, profile) {
  const all = readJson(paths.passwords(), {})
  for (const [old, entry] of Object.entries(all)) {
    if (entry.expiresAt < Date.now()) delete all[old]
  }
  all[code] = {
    code,
    userId: `tg_${tgChatId}`,
    profile: profile ?? {},
    expiresAt: Date.now() + PASSWORD_TTL_MS,
  }
  writeJson(paths.passwords(), all)
  return all[code]
}

/** Одноразовый: найденный код сразу удаляется, повторно ввести нельзя. */
export function consumePassword(code) {
  const all = readJson(paths.passwords(), {})
  const entry = Object.hasOwn(all, code) ? all[code] : null
  if (!entry) return null

  delete all[code]
  writeJson(paths.passwords(), all)

  if (entry.expiresAt < Date.now()) return null
  return entry
}

// --- Сессии ---

const SESSION_TTL_MS = 180 * 24 * 60 * 60 * 1000

/** В файле лежит только отпечаток токена: по утёкшему файлу войти нельзя. */
const tokenKey = (token) => `h_${createHash('sha256').update(token).digest('hex')}`

/** Токены, записанные до версии 0.5.0 открытым текстом, заменяем отпечатками; вход сохраняется. */
export function migrateSessions() {
  const sessions = readJson(paths.sessions(), {})
  const out = {}
  let changed = false
  for (const [key, session] of Object.entries(sessions)) {
    if (session.expiresAt < Date.now()) {
      changed = true
      continue
    }
    if (key.startsWith('h_')) out[key] = session
    else {
      out[tokenKey(key)] = session
      changed = true
    }
  }
  if (changed) writeJson(paths.sessions(), out)
}

export function createSession(token, userId) {
  const sessions = readJson(paths.sessions(), {})
  sessions[tokenKey(token)] = { userId, createdAt: Date.now(), expiresAt: Date.now() + SESSION_TTL_MS }
  writeJson(paths.sessions(), sessions)
}

export function getSession(token) {
  if (!token) return null
  const sessions = readJson(paths.sessions(), {})
  const session = sessions[tokenKey(token)]
  if (!session) return null
  if (session.expiresAt < Date.now()) return null
  if (!isAllowed(session.userId)) return null
  return session
}

export function dropSession(token) {
  const sessions = readJson(paths.sessions(), {})
  if (!sessions[tokenKey(token)]) return
  delete sessions[tokenKey(token)]
  writeJson(paths.sessions(), sessions)
}

// --- Прогресс ---

export function readProgress(userId) {
  return readJson(paths.progress(userId), null)
}

const isObject = (v) => typeof v === 'object' && v !== null && !Array.isArray(v)

/** Часы на телефоне спешат — время «из будущего» обрезаем до серверного. */
function clampWords(progress) {
  const now = Date.now()
  const out = {}
  for (const [key, word] of Object.entries(isObject(progress) ? progress : {})) {
    if (!isObject(word) || key === '__proto__') continue
    const w = { ...word }
    for (const at of ['u', 'fu', 'lu']) {
      if (at in w) w[at] = clampTime(w[at], now)
    }
    out[key] = w
  }
  return out
}

/**
 * Сводит присланное с записанным: по каждому слову остаётся более позднее. Возвращает
 * записанное и номер записи до этого — по нему видно, менял ли прогресс кто-то ещё.
 */
export function mergeAndWriteProgress(userId, payload) {
  const stored = readProgress(userId) ?? {}
  const before = stored.rev ?? 0
  const next = {
    progress: mergeProgress(stored.progress, clampWords(payload.progress)),
    prefs: mergePrefs(stored.prefs, payload.prefs),
    passes: mergePasses(stored.passes, payload.passes),
    rev: before + 1,
  }
  writeJson(paths.progress(userId), { ...next, updatedAt: new Date().toISOString() })
  return { before, data: next }
}

// --- Практика: по файлу на урок ---

const LESSONS = 16

function readPractice(userId, lesson) {
  return readJson(paths.practice(userId, lesson), null)
}

/** Уроки, где на сервере запись новее, чем у клиента. have: { урок: время }. */
export function readNewerPractice(userId, have) {
  const out = {}
  for (let n = 1; n <= LESSONS; n++) {
    const data = readPractice(userId, n)
    if (data && data.u > (have[n] ?? -1)) out[n] = data
  }
  return out
}

export function mergeAndWritePractice(userId, lesson, incoming) {
  const data = { ...incoming, u: clampTime(incoming.u, Date.now()) || 1 }
  const merged = mergePractice(readPractice(userId, lesson), data)
  writeJson(paths.practice(userId, lesson), merged)
  return merged
}

// --- Отметки «переделать» (картинка/ассоциация или звук карточки) ---

const feedbackPath = (userId) => join(DATA_DIR, 'feedback', `${userId}.json`)

/** Клиент присылает весь свой набор отметок целиком — как прогресс, поэтому запись идемпотентна. */
export function writeFeedback(userId, marks) {
  writeJson(feedbackPath(userId), { marks, updatedAt: new Date().toISOString() })
}

export function readFeedback(userId) {
  return readJson(feedbackPath(userId), null)
}

/** Все отметки всех пользователей: { userId: { marks, updatedAt } }. */
export function readAllFeedback() {
  const dir = join(DATA_DIR, 'feedback')
  if (!existsSync(dir)) return {}
  const out = {}
  for (const name of readdirSync(dir)) {
    if (!name.endsWith('.json')) continue
    out[name.slice(0, -5)] = readJson(join(dir, name), null)
  }
  return out
}
