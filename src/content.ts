import type { TabId } from './nav'
import { getSection1Panel } from './section1'

const titles: Record<TabId, string> = {
  '1': getSection1Panel().heading,
  '2': 'Наборы',
  '3': 'Словарь',
  '4': 'Настройки',
}

const hints: Record<TabId, string> = {
  '1': getSection1Panel().hint,
  '2': 'Слова урока списком. Нажми на строку — откроется скрытое. «Не знаю» отправляет слово в «Учить». Микрофон — проговорить список голосом сверху вниз.',
  '3': 'Слова, которые ты уже открывал.',
  '4': 'Цвета, звуки и анимации приложения.',
}

export function panelTitle(tab: TabId): string {
  return titles[tab]
}

export function panelHint(tab: TabId): string {
  return hints[tab]
}
