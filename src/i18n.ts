import type { Battle, BorderEntry } from './model'
import { locales, tag, dateLabel, yearSuffix } from './languages'
export const lang = locales.find((code) => tag(code) === document.documentElement.lang) ?? 'en'
export const zh = lang === 'zh'
const words = {
  en: {
    claim: 'Territorial claim',
    siege: 'Siege',
    legend: 'Epic tradition',
    traditional: 'Traditional dates',
    transfer: 'Transfer',
    capture: 'Capture',
    northeast:
      'Northeast China remained under Chinese sovereignty. Soviet troops withdrew from most of the region by May 1946. Special arrangements applied at Port Arthur and Dalian. The map does not resolve local fronts in the civil war.',
    war: 'War',
    campaign: 'Campaign',
    warNote:
      'This marker represents one site of a wider conflict. Fighting took place at multiple locations.',
    claimNote:
      'The dashed line shows a broad US claim after the 1803 purchase, before the treaties of 1818 and 1819. The limits were contested and Indigenous nations retained sovereignty across much of this territory.',
    title: 'ChronoAtlas',
    help: 'Help & sources',
    search: 'Search places, battles, years…',
    layers: 'Layers',
    language: 'English',
    home: 'Reset view',
    plus: 'Zoom in',
    minus: 'Zoom out',
    fullscreen: 'Full screen',
    exit: 'Exit full screen',
    countries: 'Polities',
    battles: 'Conflicts',
    featured: 'Key events',
    allBattles: 'View all events',
    time: 'Timeline',
    year: 'Jump to year',
    prev: 'Previous year',
    next: 'Next year',
    play: 'Play',
    pause: 'Pause',
    ce: 'AD',
    bce: 'BC',
    ancient: 'Ancient world',
    medieval: 'Middle Ages',
    modern: 'Early modern era',
    recent: 'Modern era',
    current: 'Contemporary era',
    back: 'Back',
    close: 'Close',
    speed: 'Playback speed',
    span: 'Time scale',
    full: 'All time',
    years: 'years',
    go: 'Go',
    political: 'Historical borders',
    labels: 'Place names',
    grid: 'Graticule',
    markers: 'Battle sites',
    guide: 'FAQ & sources',
    drag: 'Drag to rotate',
    pinch: 'Scroll or pinch to zoom',
    mobile: 'Drag to rotate · Pinch to zoom',
    globe: 'Interactive historical globe. Drag or use arrow keys to rotate. Use plus and minus to zoom.',
    noBattles: 'No battles recorded for this year.',
    noResults: 'No matches found.',
    suggest: 'Explore history',
    more: 'Show more',
    yearError: 'Enter a year from 3400 BC to AD 2024. There is no year zero.',
    period: 'Map interval',
    area: 'Mapped area',
    part: 'Part of',
    hour: 'Year',
    location: 'Location',
    near: 'Approximate location',
    sources: 'Further reading',
    source: 'Reference',
    info: 'Map dates refer to the boundary reconstruction. They can differ from the actual lifetime of a polity.',
    retry: 'Try again',
    failure: 'Could not load the map data.',
    loading: 'Loading atlas…',
    flag: 'Polity',
    battle: 'Battle',
    ref: 'Wikidata',
    articles: 'Wikipedia',
    filter: 'Filter this list…',
    earlier: 'Earlier',
    later: 'Later',
    previousMap: 'Previous map',
    nextMap: 'Next map',
    about: 'About the atlas',
    short: {
      'Louisiana Purchase': 'US claim',
      'Union of Soviet Socialist Republics': 'Soviet Union',
      'Republic of China': 'China',
      "Mongolian People's Republic": 'Mongolia',
      'Republic of Turkey': 'Turkey',
      'Nazi Germany': 'Germany',
      'Kingdom of Saudi Arabia': 'Saudi Arabia',
      'Republic of India': 'India',
      'Pahlavi Dynasty': 'Iran',
      'Kingdom of Egypt': 'Egypt',
      'Kingdom of Afghanistan': 'Afghanistan',
      'Kingdom of Thailand': 'Thailand',
      'Empire of Japan': 'Japan',
      'United States of America': 'United States',
      'Commonwealth of Australia': 'Australia',
      'Unitary State of Brazil': 'Brazil',
      'Russian Federation': 'Russia',
      "People's Republic of China": 'China',
      'First French Empire': 'France',
      'Republic of Brazil': 'Brazil',
      'Argentine Republic': 'Argentina',
      'Republic of Indonesia': 'Indonesia',
      'Kingdom of Spain': 'Spain',
    },
  },
}
type Translation = Omit<typeof words.en, 'short'> & { short: Record<string, string> }
export const t: Translation =
  lang === 'en' ? words[lang] : JSON.parse(document.getElementById('translation')!.textContent!)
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
