/**
 * Анимации: переворот/улёт карточки, «пульс» сердечка, конфетти. Выключаются в настройках,
 * а также сами — если в системе включено «уменьшить движение».
 */
const STORAGE_KEY = 'mnemonic-motion-v1'

function systemReduced(): boolean {
  return window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
}

let enabled = (() => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (raw === '0') return false
    if (raw === '1') return true
  } catch {
    /* ignore */
  }
  return !systemReduced()
})()

function apply(): void {
  document.documentElement.classList.toggle('no-motion', !enabled)
}
apply()

export function getMotionEnabled(): boolean {
  return enabled
}

export function setMotionEnabled(v: boolean): void {
  enabled = v
  try {
    localStorage.setItem(STORAGE_KEY, v ? '1' : '0')
  } catch {
    /* ignore */
  }
  apply()
}

// Палитра «Ночной фиесты»: розовый, золото, коралл, сирень, мятный.
const COLORS = ['#ff3d7f', '#ffc857', '#ff7a59', '#d9c8ef', '#22c38e', '#ffffff']

/** Конфетти поверх экрана (~1.6 с). Ничего не делает, если анимации выключены. */
export function burstConfetti(count = 70): void {
  if (!enabled) return
  const layer = document.createElement('div')
  layer.className = 'confetti-layer'
  layer.setAttribute('aria-hidden', 'true')
  for (let i = 0; i < count; i++) {
    const p = document.createElement('i')
    p.className = 'confetti-piece'
    const angle = (Math.random() - 0.5) * Math.PI * 0.9
    const power = 280 + Math.random() * 320
    p.style.setProperty('--dx', `${Math.sin(angle) * power}px`)
    p.style.setProperty('--dy', `${-Math.cos(angle) * power}px`)
    p.style.setProperty('--rot', `${(Math.random() - 0.5) * 1080}deg`)
    p.style.setProperty('--delay', `${Math.random() * 120}ms`)
    p.style.background = COLORS[i % COLORS.length]!
    if (i % 3 === 0) p.style.borderRadius = '50%'
    layer.append(p)
  }
  document.body.append(layer)
  window.setTimeout(() => layer.remove(), 1900)
}

/** Короткий «пульс» элемента (сердечки, кнопки). */
export function pulse(el: Element, className = 'fx-pop'): void {
  if (!enabled) return
  el.classList.remove(className)
  // перезапуск анимации
  void (el as HTMLElement).offsetWidth
  el.classList.add(className)
}
