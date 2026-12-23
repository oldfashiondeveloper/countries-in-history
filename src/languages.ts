import languages from './locales/languages.json' with { type: 'json' }
import suffixes from './locales/dates.json' with { type: 'json' }
export { languages }
export type Language = keyof typeof languages
export const locales = Object.keys(languages) as Language[]
export const tag = (code: Language) => (code === 'zh' ? 'zh-Hans' : code)
export const prefix = (code: Language) => (code === 'en' ? '' : code + '/')
export const yearSuffix = (code: Language) => (suffixes as Record<string, string>)[code] || ''
export const dateLabel = (code: Language, year: number, before: string) => {
  const num = Math.abs(year)
  if (code === 'zh' || code === 'ja') return (year < 0 ? before : '') + num + yearSuffix(code)
  if (code === 'ko') return (year < 0 ? before + ' ' : '') + num + yearSuffix(code)
  return year < 0 ? num + ' ' + before : String(num)
}
