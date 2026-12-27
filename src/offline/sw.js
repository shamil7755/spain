/*
 * Service worker: приложение открывается и работает без интернета.
 * Собирается плагином в vite.config.web.ts — тот подставляет версию и список файлов кода.
 *
 * - Код (html, js, css, шрифты, фразы) лежит в кеше своей версии целиком. Новая версия
 *   сохраняется рядом и включается, когда приложение закроют и откроют снова: страница
 *   и её файлы всегда из одной сборки.
 * - Страница: сначала сеть (чтобы сразу видеть обновления), через 3 с или без сети — из кеша.
 *   Ответ из кеша хранит заголовки COOP/COEP, без них не работает голосовой режим.
 * - Картинки и звук: из кеша, иначе из сети с сохранением. Имена у них с хешем — не устаревают.
 * - /api/ и модели голоса (/models/, их хранит сам Vosklet) не трогаем.
 */
const VERSION = '__VERSION__'
const SHELL_FILES = [/*__SHELL__*/]
const SHELL = `mnemo-shell-${VERSION}`
const MEDIA = 'mnemo-media-v1'
const VOICE = 'mnemo-voice-v1'
const PAGE_TIMEOUT_MS = 3000

const at = (path) => new URL(path, self.registration.scope).href

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(SHELL).then((cache) =>
      cache.addAll(SHELL_FILES.map((f) => new Request(at(f), f.startsWith('assets/') ? {} : { cache: 'reload' })))
    )
  )
})

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      for (const name of await caches.keys()) {
        if (name.startsWith('mnemo-shell-') && name !== SHELL) await caches.delete(name)
      }
      await dropOldMedia()
      await self.clients.claim()
    })()
  )
})

/** Картинки и записи, которых в этой версии уже нет, — удаляем. */
async function dropOldMedia() {
  const shell = await caches.open(SHELL)
  const list = await shell.match(at('offline-media.json'))
  if (!list) return
  const keep = new Set((await list.json()).files.map(([path]) => at(path)))
  const media = await caches.open(MEDIA)
  for (const req of await media.keys()) if (!keep.has(req.url)) await media.delete(req)
}

self.addEventListener('fetch', (event) => {
  const req = event.request
  if (req.method !== 'GET') return
  const url = new URL(req.url)
  if (url.origin !== location.origin) return
  const scope = new URL(self.registration.scope).pathname
  if (!url.pathname.startsWith(scope)) return
  const path = url.pathname.slice(scope.length)
  if (path.startsWith('api/') || path.startsWith('models/')) return

  if (req.mode === 'navigate') {
    if (path === '' || path === 'index.html') event.respondWith(page(req))
    return
  }
  if (path.startsWith('assets/')) event.respondWith(asset(event, url.href))
  else if (path.startsWith('vosk/')) event.respondWith(freshOr(event, VOICE))
  else event.respondWith(freshOr(event, SHELL, false))
})

async function page(req) {
  const saved = await (await caches.open(SHELL)).match(at('index.html'))
  if (!saved) return fetch(req)
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), PAGE_TIMEOUT_MS)
  try {
    const res = await fetch(req.url, { cache: 'no-store', credentials: 'same-origin', signal: ctrl.signal })
    return res.ok && !res.redirected ? res : saved
  } catch {
    return saved
  } finally {
    clearTimeout(timer)
  }
}

async function asset(event, href) {
  const req = event.request
  const range = req.headers.get('range')
  let res = (await (await caches.open(SHELL)).match(href)) || (await (await caches.open(MEDIA)).match(href))
  if (!res) {
    // Просим файл целиком, даже если нужен кусок (звук на iPhone): так его можно сохранить.
    res = await fetch(href)
    if (res.status === 200 && /\.(webp|png|jpe?g|mp3|wav|ogg|m4a)$/i.test(href)) {
      const copy = res.clone()
      event.waitUntil(
        caches
          .open(MEDIA)
          .then((c) => c.put(href, copy))
          .catch(() => {})
      )
    }
  }
  return range && res.status === 200 ? slice(res, range) : res
}

/** iPhone просит звук кусками и без ответа 206 его не играет. */
async function slice(res, range) {
  const m = /^bytes=(\d*)-(\d*)$/.exec(range)
  if (!m || (!m[1] && !m[2])) return res
  const buf = await res.arrayBuffer()
  const size = buf.byteLength
  const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]))
  const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1
  if (start > end) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } })
  const headers = new Headers(res.headers)
  headers.delete('Content-Encoding')
  headers.set('Content-Range', `bytes ${start}-${end}/${size}`)
  headers.set('Content-Length', String(end - start + 1))
  headers.set('Accept-Ranges', 'bytes')
  return new Response(buf.slice(start, end + 1), { status: 206, statusText: 'Partial Content', headers })
}

/** Файлы без хеша в имени: сначала сеть, без неё — сохранённое. */
async function freshOr(event, cacheName, store = true) {
  const req = event.request
  try {
    const res = await fetch(req)
    if (store && res.status === 200) {
      const copy = res.clone()
      event.waitUntil(
        caches
          .open(cacheName)
          .then((c) => c.put(req.url, copy))
          .catch(() => {})
      )
    }
    return res
  } catch (e) {
    const saved = await (await caches.open(cacheName)).match(req.url)
    if (saved) return saved
    throw e
  }
}
