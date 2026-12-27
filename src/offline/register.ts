/**
 * Работа без интернета. Service worker (src/offline/sw.js) при первом заходе сохраняет сам
 * код приложения, а картинки и звук — по мере показа. «Скачать всё» в «Настройках» докачивает
 * остальное заранее.
 *
 * Есть только в веб-сборке: офлайн-папке `dist` он не нужен, а внутри Telegram на iPhone
 * service worker'ов не бывает — там работает ярлык на экране «Домой».
 */

/** Кеш картинок и звука; то же имя — в sw.js. */
const MEDIA_CACHE = 'mnemo-media-v1'
/** Скачиваем по нескольку файлов сразу: по одному 1000 файлов едут слишком долго. */
const PARALLEL = 6

export function offlineSupported(): boolean {
  return (
    import.meta.env.PROD &&
    /^https?:$/.test(location.protocol) &&
    'serviceWorker' in navigator &&
    'caches' in window
  )
}

export function registerServiceWorker(): void {
  if (!offlineSupported()) return
  // После загрузки страницы: сохранение кода не должно тормозить первый показ.
  const go = (): void => void navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(() => {})
  if (document.readyState === 'complete') go()
  else window.addEventListener('load', go, { once: true })
}

type MediaList = { files: [path: string, bytes: number][] }

export type OfflineState = { done: number; total: number; bytesLeft: number; bytesTotal: number }

const urlOf = (path: string): string => new URL(path, document.baseURI).href

async function loadList(): Promise<MediaList['files']> {
  const res = await fetch('offline-media.json')
  if (!res.ok) throw new Error('offline-media')
  return ((await res.json()) as MediaList).files
}

async function missing(files: MediaList['files']): Promise<MediaList['files']> {
  const cache = await caches.open(MEDIA_CACHE)
  const have = new Set((await cache.keys()).map((r) => r.url))
  return files.filter(([path]) => !have.has(urlOf(path)))
}

function stateOf(files: MediaList['files'], left: MediaList['files']): OfflineState {
  const sum = (list: MediaList['files']): number => list.reduce((n, [, bytes]) => n + bytes, 0)
  return { done: files.length - left.length, total: files.length, bytesLeft: sum(left), bytesTotal: sum(files) }
}

export async function getOfflineState(): Promise<OfflineState> {
  const files = await loadList()
  return stateOf(files, await missing(files))
}

/** Докачивает недостающее. Прерванное продолжится с того же места. */
export async function downloadAll(onProgress: (s: OfflineState) => void, signal: AbortSignal): Promise<OfflineState> {
  // Просим систему не удалять скачанное, когда на телефоне мало места.
  void navigator.storage?.persist?.().catch(() => false)
  const files = await loadList()
  const queue = await missing(files)
  const cache = await caches.open(MEDIA_CACHE)
  const state = stateOf(files, queue)
  onProgress({ ...state })
  let failed: unknown = null
  const worker = async (): Promise<void> => {
    for (;;) {
      const next = queue.shift()
      if (!next || signal.aborted || failed) return
      try {
        const res = await fetch(urlOf(next[0]), { signal })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        await cache.put(urlOf(next[0]), res)
      } catch (e) {
        if (!signal.aborted) failed = e
        return
      }
      state.done++
      state.bytesLeft -= next[1]
      onProgress({ ...state })
    }
  }
  await Promise.all(Array.from({ length: PARALLEL }, worker))
  if (failed) throw failed
  return state
}
