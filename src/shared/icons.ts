/**
 * Свои значки для кнопок: контур 24×24, цвет — как у текста рядом. Системные эмодзи на каждом
 * телефоне выглядят по-своему и не попадают в цвета темы.
 */
const PATHS = {
  back: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
  book: '<path d="M12 6.5C10 5 7 4.5 3.5 4.5v13c3.5 0 6.5.5 8.5 2 2-1.5 5-2 8.5-2v-13C17 4.5 14 5 12 6.5zM12 6.5v13"/>',
  cards: '<rect x="4" y="7" width="11" height="14" rx="2"/><path d="M8.5 3.5H18a2 2 0 0 1 2 2V17"/>',
  puzzle: '<path d="M4 8h4.2a2.3 2.3 0 1 1 4.4 0H17v4.2a2.3 2.3 0 1 1 0 4.4V21H4z"/>',
  sound: '<path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4.2 4.2 0 0 1 0 6M18.2 6.3a8 8 0 0 1 0 11.4"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>',
  eye: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="2.8"/>',
  image: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="9.8" r="1.6"/><path d="M4 17.5l5-4.5 3.5 3 3-2.5 5 4"/>',
  shuffle: '<path d="M3.5 7H7c5 0 5 10 10 10h3.5M3.5 17H7c1.8 0 3-1.3 3.9-3M13.2 10c.9-1.7 2-3 3.8-3h3.5M17.5 4l3 3-3 3M17.5 14l3 3-3 3"/>',
  pin: '<path d="M8.5 3.5h7l-1 6 3 3.5v1.5h-11V13l3-3.5zM12 14.5V21"/>',
  target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r=".8"/>',
  chart: '<path d="M4 20.5h16M6.5 17v-5M12 17V5.5M17.5 17V9"/>',
  repeat: '<path d="M4 11.5a6 6 0 0 1 6-6h9M16 2.5l3 3-3 3M20 12.5a6 6 0 0 1-6 6H5M8 21.5l-3-3 3-3"/>',
  bulb: '<path d="M9 17.5h6M10 20.5h4M8.7 14.5a6 6 0 1 1 6.6 0c-.5.5-.7 1.5-.7 3H9.4c0-1.5-.2-2.5-.7-3z"/>',
  star: '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z"/>',
  play: '<path d="M7.5 4.5v15l12-7.5z"/>',
  list: '<path d="M8.5 6H20M8.5 12H20M8.5 18H20M4 6h.01M4 12h.01M4 18h.01"/>',
  check: '<path d="M4.5 12.5l5 5 10-11"/>',
  cross: '<path d="M6 6l12 12M18 6L6 18"/>',
  question: '<path d="M8.5 8.8a3.6 3.6 0 1 1 5.6 3c-1.3.9-2.1 1.6-2.1 3.2M12 19h.01"/>',
  exclaim: '<path d="M12 4.5v10M12 19h.01"/>',
  minus: '<path d="M5 12h14"/>',
  warn: '<path d="M12 4L2.8 20h18.4zM12 10v4.5M12 17.3h.01"/>',
  more: '<path d="M6 12h.01M12 12h.01M18 12h.01"/>',
  search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L20.5 20.5"/>',
  trophy: '<path d="M7.5 4h9v5.5a4.5 4.5 0 0 1-9 0zM7.5 5.5H4c0 3 1.2 5 3.7 5.3M16.5 5.5H20c0 3-1.2 5-3.7 5.3M12 14v3.5M8.5 20.5h7M9.5 20.5c0-2 1-3 2.5-3s2.5 1 2.5 3"/>',
} as const

export type IconName = keyof typeof PATHS

export function iconHtml(name: IconName): string {
  const heavy = name === 'more' ? ' ic--dots' : ''
  return `<svg class="ic ic--${name}${heavy}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${PATHS[name]}</svg>`
}

export function icon(name: IconName, className = ''): SVGElement {
  const t = document.createElement('template')
  t.innerHTML = iconHtml(name)
  const svg = t.content.firstElementChild as SVGElement
  if (className) svg.classList.add(...className.split(' '))
  return svg
}

/** Кнопка или строка «значок + текст» (текст можно не давать). */
export function setIconText<T extends HTMLElement>(node: T, name: IconName, text = ''): T {
  node.replaceChildren(icon(name), ...(text ? [document.createTextNode(` ${text}`)] : []))
  return node
}
