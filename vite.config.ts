import { defineConfig, type Plugin } from 'vite'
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


/**
 * Из файла на диске (file://) браузер не выполняет ES-модули: origin считается чужим,
 * и скрипт молча не запускается — экран остаётся пустым. Поэтому бандл собирается
 * в формате iife, а type="module" заменяется на defer.
 *
 * Именно defer, а не просто удаление: модули откладываются до разбора документа
 * автоматически, а обычный скрипт выполняется сразу и не находит <div id="app">,
 * потому что тело страницы ещё не прочитано.
 */
function classicScriptForFileProtocol(): Plugin {
  return {
    name: 'classic-script-for-file-protocol',
    transformIndexHtml: {
      order: 'post',
      handler(html) {
        return html.replace(/\s+type="module"/g, ' defer').replace(/\s+crossorigin/g, '')
      },
    },
  }
}

/**
 * Офлайн-сборка: папка `dist` со страницей и отдельными файлами картинок и звука.
 * Раньше всё зашивалось в один HTML (vite-plugin-singlefile), но текстовая запись
 * картинки на треть длиннее самого файла, и на 96 МБ изображений документ распухал
 * до 228 МБ — браузер такой уже не тянет. С отдельными файлами потолка нет,
 * и грузятся они по мере надобности, а не все сразу.
 */
export default defineConfig({
  define: buildInfo(),
  base: './',
  plugins: [classicScriptForFileProtocol()],
  build: {
    outDir: 'dist',
    assetsInlineLimit: 0,
    target: ['es2020', 'chrome87', 'safari14'],
    rollupOptions: {
      output: {
        format: 'iife',
        inlineDynamicImports: true,
      },
    },
  },
})
