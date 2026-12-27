import { defineConfig, type Plugin } from 'vite'
import { execSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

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

/**
 * Работа без интернета: после сборки пишет sw.js (src/offline/sw.js + список файлов кода)
 * и offline-media.json — картинки и звук для кнопки «Скачать всё».
 */
function offlineWorker(): Plugin {
  let outDir = 'dist-web'
  return {
    name: 'offline-worker',
    apply: 'build',
    configResolved(config) {
      outDir = config.build.outDir
    },
    writeBundle() {
      const shell = ['index.html', 'manifest.webmanifest', 'favicon.svg', 'icon-180.png', 'icon-192.png']
      const media: [string, number][] = []
      for (const name of readdirSync(join(outDir, 'assets')).sort()) {
        const file = `assets/${name}`
        if (/\.(webp|png|jpe?g|mp3|wav|ogg|m4a)$/i.test(name)) media.push([file, statSync(join(outDir, file)).size])
        // Шрифты: старый формат .woff и чужие алфавиты телефону не нужны.
        else if (/\.woff2$/.test(name) ? /-(latin|cyrillic)-\d/.test(name) : /\.(js|css|svg)$/.test(name)) shell.push(file)
      }
      writeFileSync(join(outDir, 'offline-media.json'), JSON.stringify({ files: media }))
      shell.push('offline-media.json')
      const hash = createHash('sha256')
      for (const file of shell) hash.update(file).update(readFileSync(join(outDir, file)))
      const source = readFileSync(new URL('./src/offline/sw.js', import.meta.url), 'utf8')
      writeFileSync(
        join(outDir, 'sw.js'),
        source
          .replace('__VERSION__', hash.update(source).digest('hex').slice(0, 12))
          .replace('/*__SHELL__*/', shell.map((f) => JSON.stringify(f)).join(', '))
      )
    },
  }
}

/** Веб-сборка для хостинга: картинки отдельными файлами, грузятся по мере надобности. */
export default defineConfig({
  define: buildInfo(),
  base: './',
  plugins: [offlineWorker()],
  build: {
    outDir: 'dist-web',
    assetsInlineLimit: 4096,
    // WebView в Telegram отстаёт от десктопных браузеров, особенно на iOS:
    // при слишком свежем синтаксисе бандл не разбирается и экран остаётся пустым.
    target: ['es2020', 'chrome87', 'safari14'],
  },
})
