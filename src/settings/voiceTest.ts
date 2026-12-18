/**
 * Временная ссылка на страницу «Проверка голоса» (public/voice-test.html): работает ли на
 * телефоне запись с микрофона и встроенное распознавание речи. Страница отдельная и без
 * входа — её же можно открыть в Safari и сравнить с режимом приложения. Убрать, когда
 * способ для голосового режима будет выбран.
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
    'Откроется страница проверки микрофона и распознавания речи. Ту же страницу можно открыть в Safari: spainlearn123.duckdns.org/voice-test.html'

  const link = document.createElement('a')
  link.className = 'voice-test-btn'
  link.href = 'voice-test.html?v=2'
  link.textContent = 'Открыть проверку голоса →'

  group.append(title, note, link)
  return group
}
