/**
 * Единая нормализация испанского слова — общий ключ для прогресса, картинок и звука.
 *
 * Раньше эта функция была скопирована в четырёх модулях; любое расхождение между
 * копиями приводило бы к тому, что прогресс пишется по одному ключу, а картинка
 * ищется по другому. Менять правила нормализации можно только здесь.
 */
export function normalizeWord(value: string): string {
  return value
    .toLowerCase()
    .normalize('NFD')
    .replace(/\p{M}+/gu, '')
    .replace(/^[!¡¿?]+/gu, '')
    .replace(/[!?.,…]+$/gu, '')
    .trim()
}

/**
 * Ключ для поиска файла картинки или звука. В отличие от normalizeWord дополнительно
 * приводит пробелы и подчёркивания к дефису, поэтому «por qué.png», «por-que.png» и
 * «por_que.png» считаются одним файлом, а ударения в имени («cuándo.png») не мешают.
 *
 * Для ключей прогресса не подходит: normalizeWord менять нельзя, иначе уже сохранённый
 * прогресс потеряет привязку к словам.
 */
export function assetKey(value: string): string {
  return normalizeWord(value).replace(/[\s_-]+/g, '-')
}

/** Имя папки урока в ассетах: 1 → `lesson-01`. */
export function lessonFolderKey(lessonNumber: number): string {
  return `lesson-${String(lessonNumber).padStart(2, '0')}`
}

/** Номер урока из идентификатора темы (`lesson-01` → 1); 0, если формат не подошёл. */
export function lessonNumberFromId(id: string): number {
  const match = /^lesson-(\d+)$/.exec(id)
  return match ? Number(match[1]) : 0
}
