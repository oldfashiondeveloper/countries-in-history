import { calendar, serial } from './model'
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
  (entry.id < 0 && names['_dispute:' + entry.name]) ||
  (short && (t.short as Record<string, string>)[entry.name]) ||
  ((lang !== 'en' || entry.id < 0) && names[entry.name]) ||
  entry.name
export const eventName = (e: Battle) => {
  const name = (zh && e.zh) || names[e.id] || e.name
  return e.kind === 'birth' ? t.birthTitle.replace('{name}', name) : name
}
export const warName = (e: Battle) => (zh && e.warZh) || names[e.war] || e.war
export let astronomical = new URLSearchParams(location.search).get('calendar') === 'astro'
export function setAstronomical(value: boolean) {
  astronomical = value
}
export const displayYear = (year: number) => (astronomical ? serial(year) : year)
export const yearText = (year: number) => (astronomical ? String(serial(year)) : dateLabel(lang, year, t.bce))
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
  if (astronomical && /^[-−]?\d{1,4}$/.test(value)) return calendar(Number(value.replace('−', '-')))
  if (!/^(ad|bc|bce|ce|-)?\d{1,4}(bc|bce|ad|ce)?$/.test(value)) return 0
  const n = Number(value.match(/\d+/)![0])
  return /bc|-/.test(value) ? -n : n
}
