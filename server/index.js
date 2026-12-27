import { createServer } from 'node:http'
import { randomBytes } from 'node:crypto'

import { validateInitData, escapeHtml } from './lib/telegram.js'
import {
  isAllowed,
  allowUser,
  touchUser,
  consumePassword,
  createSession,
  getSession,
  dropSession,
  getUser,
  readProgress,
  mergeAndWriteProgress,
  readNewerPractice,
  mergeAndWritePractice,
  migrateSessions,
  getDataDir,
  readFeedback,
  writeFeedback,
} from './lib/store.js'
import { startBot, notifyAdmin } from './bot.js'

const PORT = Number(process.env.PORT || 8790)
const MAX_BODY = 1024 * 1024 // прогресс по всем урокам или практика одного урока заведомо меньше

/** Ошибка запроса: её текст можно показать клиенту. Остальные ошибки — только в журнал. */
class RequestError extends Error {
  constructor(status, code) {
    super(code)
    this.status = status
  }
}

/*
 * Подбор пароля. Код живёт 30 минут, поэтому хватает счётчика в памяти: с одного адреса — 10
 * неудач за 15 минут. Перебор с многих адресов бесполезен: в коде 8 знаков, вариантов 10¹².
 */
const WINDOW_MS = 15 * 60 * 1000
const MAX_FAILS = 10
const fails = new Map()

function failsOf(key) {
  const recent = (fails.get(key) ?? []).filter((t) => t > Date.now() - WINDOW_MS)
  if (recent.length) fails.set(key, recent)
  else fails.delete(key)
  return recent.length
}

function recordFail(key) {
  fails.set(key, [...(fails.get(key) ?? []), Date.now()].slice(-MAX_FAILS))
}

setInterval(() => {
  for (const key of [...fails.keys()]) failsOf(key)
}, WINDOW_MS).unref()

/** Адрес клиента: nginx ставит X-Real-IP сам, снаружи до сервера напрямую не достучаться. */
function clientIp(req) {
  return String(req.headers['x-real-ip'] || req.socket.remoteAddress || 'unknown')
}

function json(res, status, payload) {
  const body = JSON.stringify(payload)
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
  })
  res.end(body)
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let size = 0
    const chunks = []
    req.on('data', (chunk) => {
      size += chunk.length
      if (size > MAX_BODY) {
        reject(new RequestError(413, 'too_large'))
        req.resume()
        return
      }
      chunks.push(chunk)
    })
    req.on('end', () => {
      if (!chunks.length) return resolve({})
      try {
        const body = JSON.parse(Buffer.concat(chunks).toString('utf8'))
        if (typeof body !== 'object' || body === null || Array.isArray(body)) throw new Error('не объект')
        resolve(body)
      } catch {
        reject(new RequestError(400, 'invalid_json'))
      }
    })
    req.on('error', reject)
  })
}

function bearer(req) {
  const header = req.headers.authorization || ''
  return header.startsWith('Bearer ') ? header.slice(7).trim() : null
}

function requireSession(req, res) {
  const session = getSession(bearer(req))
  if (!session) {
    json(res, 401, { ok: false, error: 'unauthorized' })
    return null
  }
  return session
}

function profileFromTelegram(user) {
  return {
    tgChatId: String(user.id),
    name: [user.first_name, user.last_name].filter(Boolean).join(' ') || null,
    username: user.username ?? null,
  }
}

function issueToken(userId) {
  const token = randomBytes(32).toString('hex')
  createSession(token, userId)
  return token
}

// --- Маршруты ---

/** Вход из Telegram Mini App: подпись initData проверяется ключом бота. */
async function authTelegram(req, res) {
  const { initData } = await readBody(req)
  const tgUser = validateInitData(initData)

  if (!tgUser) {
    json(res, 401, { ok: false, error: 'bad_signature' })
    return
  }

  const userId = `tg_${tgUser.id}`
  const profile = profileFromTelegram(tgUser)

  if (!isAllowed(userId)) {
    json(res, 403, { ok: false, error: 'denied', userId })
    return
  }

  const user = touchUser(userId, profile)
  json(res, 200, { ok: true, user, token: issueToken(userId) })
}

/** Вход из обычного браузера по одноразовому коду от админа. */
async function authPassword(req, res) {
  const { password } = await readBody(req)
  const ip = clientIp(req)
  if (failsOf(ip) >= MAX_FAILS) {
    json(res, 429, { ok: false, error: 'too_many_attempts' })
    return
  }
  const code = String(password || '').trim().toUpperCase()

  if (!code) {
    json(res, 400, { ok: false, error: 'empty' })
    return
  }

  const entry = consumePassword(code)
  if (!entry) {
    recordFail(ip)
    json(res, 401, { ok: false, error: 'invalid_or_expired' })
    return
  }

  const user = allowUser(entry.userId, entry.profile)
  json(res, 200, { ok: true, user, token: issueToken(entry.userId) })

  await notifyAdmin(
    `🔓 <b>Вход по паролю</b>\n\n` +
      `👤 ${escapeHtml(user.name ?? '—')}${user.username ? ` @${escapeHtml(user.username)}` : ''}\n` +
      `🆔 <code>${user.userId}</code>`,
  )
}

async function handle(req, res) {
  const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`)
  const path = url.pathname
  const method = req.method || 'GET'

  if (path === '/api/health') {
    json(res, 200, { ok: true })
    return
  }

  if (path === '/api/auth/telegram' && method === 'POST') return authTelegram(req, res)
  if (path === '/api/auth/password' && method === 'POST') return authPassword(req, res)

  if (path === '/api/auth/logout' && method === 'POST') {
    const token = bearer(req)
    if (token) dropSession(token)
    json(res, 200, { ok: true })
    return
  }

  if (path === '/api/me' && method === 'GET') {
    const session = requireSession(req, res)
    if (!session) return
    json(res, 200, { ok: true, userId: session.userId, user: getUser(session.userId) })
    return
  }

  if (path === '/api/progress') {
    const session = requireSession(req, res)
    if (!session) return

    if (method === 'GET') {
      json(res, 200, { ok: true, data: readProgress(session.userId) })
      return
    }

    if (method === 'PUT') {
      const body = await readBody(req)
      const { before, data } = mergeAndWriteProgress(session.userId, body)
      // Между синхронизациями прогресс менял кто-то ещё — отдаём сведённое целиком.
      const changedElsewhere = body.merge === true && body.rev !== before
      json(res, 200, { ok: true, rev: data.rev, ...(changedElsewhere ? { data } : {}) })
      return
    }
  }

  if (path === '/api/practice') {
    const session = requireSession(req, res)
    if (!session) return

    if (method === 'GET') {
      const have = {}
      for (const part of (url.searchParams.get('have') ?? '').split(',')) {
        const m = /^(\d{1,2}):(\d{1,16})$/.exec(part)
        if (m) have[m[1]] = Number(m[2])
      }
      json(res, 200, { ok: true, lessons: readNewerPractice(session.userId, have) })
      return
    }

    if (method === 'PUT') {
      const { lesson, data } = await readBody(req)
      if (!Number.isInteger(lesson) || lesson < 1 || lesson > 16 || typeof data !== 'object' || data === null) {
        throw new RequestError(400, 'bad_practice')
      }
      const merged = mergeAndWritePractice(session.userId, lesson, data)
      json(res, 200, { ok: true, u: merged.u, ...(merged.u !== data.u ? { data: merged } : {}) })
      return
    }
  }

  if (path === '/api/feedback') {
    const session = requireSession(req, res)
    if (!session) return

    if (method === 'GET') {
      json(res, 200, { ok: true, data: readFeedback(session.userId) })
      return
    }

    if (method === 'PUT') {
      const body = await readBody(req)
      const marks = body.marks && typeof body.marks === 'object' ? body.marks : {}
      writeFeedback(session.userId, marks)
      json(res, 200, { ok: true })
      return
    }
  }

  json(res, 404, { ok: false, error: 'not_found' })
}

const server = createServer((req, res) => {
  handle(req, res).catch((err) => {
    const known = err instanceof RequestError
    if (!known) console.error('[api] error:', err.message)
    if (!res.headersSent) json(res, known ? err.status : 500, { ok: false, error: known ? err.message : 'server_error' })
  })
})

migrateSessions()

// Слушаем только localhost — наружу пускает исключительно nginx.
server.listen(PORT, '127.0.0.1', () => {
  console.log(`[api] http://127.0.0.1:${PORT}, данные в ${getDataDir()}`)
})

startBot()
