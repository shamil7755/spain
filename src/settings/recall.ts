/**
 * «Сначала вспомнить»: у слова, на которое уже отвечали, перевод и картинка сперва скрыты —
 * вспоминаешь сам, потом нажимаешь и проверяешь. Иначе «знаю» легко нажать, просто прочитав ответ.
 */
const STORAGE_KEY = 'mnemonic-recall-first-v1'

let enabled = (() => {
  try {
    return localStorage.getItem(STORAGE_KEY) !== '0'
  } catch {
    return true
  }
})()

export function getRecallFirst(): boolean {
  return enabled
}

export function setRecallFirst(v: boolean): void {
  enabled = v
  try {
    localStorage.setItem(STORAGE_KEY, v ? '1' : '0')
  } catch {
    /* приватный режим — до закрытия вкладки */
  }
}
