import { defineConfig } from 'vite'
import { execSync } from 'node:child_process'
import { readFileSync } from 'node:fs'

/** Версия и время сборки — показываются внизу «Настроек»; сборка идёт на сервере при выкладке. */
function buildInfo() {
  const version = JSON.parse(readFileSync(new URL('./package.json', import.meta.url), 'utf8')).version
  let commit = ''
  try {
    commit = execSync('git rev-parse --short HEAD').toString().trim()
  } catch {
    // нет git — обойдёмся без хеша
  }
  return {
    __APP_VERSION__: JSON.stringify(version),
    __APP_COMMIT__: JSON.stringify(commit),
    __BUILD_TIME__: JSON.stringify(new Date().toISOString()),
  }
}

/** Веб-сборка для хостинга: картинки отдельными файлами, грузятся по мере надобности. */
export default defineConfig({
  define: buildInfo(),
  base: './',
  build: {
    outDir: 'dist-web',
    assetsInlineLimit: 4096,
    // WebView в Telegram отстаёт от десктопных браузеров, особенно на iOS:
    // при слишком свежем синтаксисе бандл не разбирается и экран остаётся пустым.
    target: ['es2020', 'chrome87', 'safari14'],
  },
})
