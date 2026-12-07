import './styles/main.css'
// Палитру ставим до первой отрисовки и до setupTelegramUi (он берёт цвет фона для шапки Telegram).
import './settings/palette'
import { ALL_LESSON_WORDS } from './section1'
import { mountApp } from './mount'
import { displayName, ensureAuthorized } from './auth/gate'
import { hydrateFromServer, startProgressSync } from './auth/sync'
import { hydrateFeedbackFromServer } from './section1/cardFeedback'
import { setupTelegramUi } from './auth/telegramUi'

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
  await Promise.all([hydrateFromServer(), hydrateFeedbackFromServer()])
  startProgressSync()

  host.replaceChildren()
  mountApp(host, { userName: displayName(session) })

  document.documentElement.dataset.lessonWordSets = String(ALL_LESSON_WORDS.length)
}

void start(root)
