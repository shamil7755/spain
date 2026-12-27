import './styles/main.css'

// iOS игнорирует user-scalable=no: гасим щипок и двойной тап вручную.
for (const ev of ['gesturestart', 'gesturechange', 'gestureend']) {
  document.addEventListener(ev, (e) => e.preventDefault(), { passive: false })
}
let lastTouchEnd = 0
let lastTouchTarget: EventTarget | null = null
document.addEventListener(
  'touchend',
  (e) => {
    const now = Date.now()
    // Только второй быстрый тап по тому же месту: разные кнопки подряд нажимаются как обычно.
    if (now - lastTouchEnd < 350 && e.target === lastTouchTarget) e.preventDefault()
    lastTouchEnd = now
    lastTouchTarget = e.target
  },
  { passive: false },
)
document.addEventListener('dblclick', (e) => e.preventDefault(), { passive: false })
document.addEventListener('contextmenu', (e) => {
  const t = e.target as HTMLElement | null
  if (!t?.closest('input, textarea')) e.preventDefault()
})
// Палитру ставим до первой отрисовки и до setupTelegramUi (он берёт цвет фона для шапки Telegram).
import './settings/palette'
import { ALL_LESSON_WORDS } from './section1'
import { mountApp } from './mount'
import { displayName, ensureAuthorized } from './auth/gate'
import { adoptUser, hydrateFromServer, startProgressSync } from './auth/sync'
import { seedLessonPasses } from './section1/lessonPasses'
import { getLessonMasteredCount, prepareReviews } from './section3/progress'
import { hydrateFeedbackFromServer } from './section1/cardFeedback'
import { setupTelegramUi } from './auth/telegramUi'
import { registerServiceWorker } from './offline/register'

const root = document.querySelector<HTMLElement>('#app')
if (!root) {
  throw new Error('#app не найден')
}

declare global {
  interface Window {
    __appBooted?: boolean
  }
}

async function start(host: HTMLElement): Promise<void> {
  // Снимаем страховку из index.html: модуль доехал и выполняется.
  window.__appBooted = true

  // Полный экран и отступы просим сразу: иначе заглушка успевает моргнуть в окне обычного размера.
  setupTelegramUi()

  // До авторизации приложение не монтируем: на экране заглушка или ввод пароля.
  const session = await ensureAuthorized(host)

  // Прогресс и отметки «переделать» подтягиваем до первой отрисовки, чтобы счётчики уроков
  // и кнопки на карточках были сразу верные.
  // Без связи — сразу дальше: синхронизация догонит, когда интернет появится.
  if (adoptUser(session.user?.userId)) return
  if (!session.offline) await Promise.all([hydrateFromServer(), hydrateFeedbackFromServer()])
  startProgressSync()
  prepareReviews()
  // Счётчик прохождений появился в 0.4.24: уже пройденным урокам — по одному прохождению.
  seedLessonPasses(
    ALL_LESSON_WORDS.map((l) => l.lessonNumber),
    (n) => {
      const { mastered, total } = getLessonMasteredCount(n)
      return total > 0 && mastered >= total
    }
  )

  host.replaceChildren()
  mountApp(host, { userName: displayName(session) })

  document.documentElement.dataset.lessonWordSets = String(ALL_LESSON_WORDS.length)
}

registerServiceWorker()
void start(root)
