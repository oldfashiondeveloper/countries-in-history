import english from './locales/en.json'
import type { Battle, BorderEntry } from './model'
import { locales, tag, dateLabel, yearSuffix } from './languages'
export const lang = locales.find((code) => tag(code) === document.documentElement.lang) ?? 'en'
export const zh = lang === 'zh'
type Translation = Omit<typeof english.dict, 'short'> & { short: Record<string, string> }
export const t: Translation =
  lang === 'en' ? english.dict : JSON.parse(document.getElementById('translation')!.textContent!)
export let names: Record<string, string> = {}
export function setNames(value: Record<string, string>) {
  names = value
}
export const label = (entry: BorderEntry, short = false) =>
  (short && (t.short as Record<string, string>)[entry.name]) ||
  ((lang !== 'en' || entry.id < 0) && names[entry.name]) ||
  entry.name
export const eventName = (e: Battle) => (zh && e.zh) || names[e.id] || e.name
export const warName = (e: Battle) => (zh && e.warZh) || names[e.war] || e.war
export const yearText = (year: number) => dateLabel(lang, year, t.bce)
export const range = (a: number, b?: number) =>
  b && b !== a ? yearText(a) + ' – ' + yearText(b) : yearText(a)
export const era = (y: number) =>
  y < 500 ? t.ancient : y < 1500 ? t.medieval : y < 1800 ? t.modern : y < 1946 ? t.recent : t.current
export const parseDate = (input: string) => {
  const value = input
    .trim()
    .toLowerCase()
    .replace(t.bce.toLowerCase(), 'bc')
    .replace(t.ce.toLowerCase(), 'ad')
    .replace(yearSuffix(lang), '')
    .replace(/\s+/g, '')
    .toLowerCase()
  if (!/^(ad|bc|bce|ce|-)?\d{1,4}(bc|bce|ad|ce)?$/.test(value)) return 0
  const n = Number(value.match(/\d+/)![0])
  return /bc|-/.test(value) ? -n : n
}
