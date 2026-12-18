/**
 * Временная ссылка на страницу «Проверка голоса» (public/voice-test.html): распознавание речи
 * прямо в телефоне движком Vosk (встроенное распознавание iOS 27 глохнет после первого сеанса).
 * Страница отдельная и без входа: ей нужны заголовки изоляции (COOP/COEP), которые сервер
 * отдаёт только для неё. Убрать, когда голосовой режим будет готов.
 */
export function createVoiceTestGroup(): HTMLElement {
  const group = document.createElement('section')
  group.className = 'settings-group'

  const title = document.createElement('h2')
  title.className = 'settings-group-title'
  title.textContent = '🎙 Проверка голоса'

  const note = document.createElement('p')
  note.className = 'settings-note'
  note.textContent =
    'Распознавание речи прямо в телефоне, без интернета. Модели скачаются один раз: испанская 40 МБ и русская 46 МБ — лучше по Wi-Fi.'

  const link = document.createElement('a')
  link.className = 'voice-test-btn'
  link.href = 'voice-test.html?v=4'
  link.textContent = 'Открыть проверку голоса →'

  group.append(title, note, link)
  return group
}
