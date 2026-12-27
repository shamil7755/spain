import { downloadAll, getOfflineState, offlineSupported, type OfflineState } from '../offline/register'

const mb = (bytes: number): string => `${Math.max(1, Math.round(bytes / 1024 / 1024))} МБ`

/** Идёт скачивание. Живёт вне экрана: из настроек можно уйти и вернуться. */
let abort: AbortController | null = null
let showCurrent: (s: OfflineState) => void = () => {}

/** Настройка «Без интернета»: скачать все картинки и озвучку заранее. null — здесь это невозможно. */
export function createOfflineGroup(): HTMLElement | null {
  if (!import.meta.env.PROD || location.protocol === 'file:') return null
  const group = document.createElement('section')
  group.className = 'settings-group'
  const title = document.createElement('h2')
  title.className = 'settings-group-title'
  title.textContent = 'Без интернета'
  const note = document.createElement('p')
  note.className = 'settings-note'
  note.setAttribute('aria-live', 'polite')
  group.append(title, note)

  if (!offlineSupported()) {
    note.textContent =
      'Здесь телефон не даёт сохранить приложение. Открой его в Safari или Chrome и добавь ярлык на экран «Домой» — с ярлыка оно работает и без интернета.'
    return group
  }

  const bar = document.createElement('div')
  bar.className = 'settings-progress'
  const fill = document.createElement('i')
  bar.append(fill)
  const btn = document.createElement('button')
  btn.type = 'button'
  btn.className = 'settings-button'
  group.append(bar, btn)
  bar.hidden = true
  btn.hidden = true
  note.textContent = 'Проверяю, что уже скачано…'

  function show(s: OfflineState): void {
    const ready = s.done >= s.total
    fill.style.width = `${(1 - s.bytesLeft / Math.max(1, s.bytesTotal)) * 100}%`
    bar.hidden = ready || (!abort && s.done === 0)
    btn.hidden = ready
    btn.textContent = abort ? 'Остановить' : `Скачать всё · ${mb(s.bytesLeft)}`
    note.textContent = ready
      ? 'Всё скачано: уроки, картинки и озвучка работают без интернета. Ответы отправятся, когда связь появится.'
      : abort
        ? `Скачиваю: ${mb(s.bytesTotal - s.bytesLeft)} из ${mb(s.bytesTotal)}. Не закрывай приложение.`
        : 'Уроки открываются без интернета сами. Картинки и озвучка — только те, что ты уже видел; скачай остальное заранее, лучше по Wi-Fi.'
  }

  showCurrent = show

  async function refresh(): Promise<void> {
    try {
      show(await getOfflineState())
    } catch {
      note.textContent = 'Не получилось проверить, что скачано. Проверь интернет и открой настройки снова.'
    }
  }

  btn.addEventListener('click', async () => {
    if (abort) {
      abort.abort()
      return
    }
    abort = new AbortController()
    let failed = false
    try {
      await downloadAll((s) => showCurrent(s), abort.signal)
    } catch {
      failed = true
    }
    abort = null
    await refresh()
    if (failed) note.textContent = 'Скачивание прервалось: нет связи или не хватает места. Нажми ещё раз — продолжу с того же места.'
  })

  void refresh()
  return group
}
