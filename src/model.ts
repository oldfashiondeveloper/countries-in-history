import palette from './colors.json'
import type { Border, BorderEntry } from '../scripts/borders-loader'

export type { Border, BorderEntry }
export interface Battle {
  id: string
  name: string
  zh: string
  lon: number
  lat: number
  year: number
  end?: number
  approx: boolean
  source?: string
  kind?: 'battle' | 'siege' | 'war' | 'campaign' | 'transfer' | 'capture' | 'legend' | 'milestone' | 'birth'
  uncertain?: boolean
  collection?: string
  war: string
  warZh: string
  wiki?: string
  wikiZh?: string
  rank: number
}

export type Point = { lon: number; lat: number }
export const first = -3400,
  last = 2024
export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(v, b))
export const wrap = (v: number) => (((v % 360) + 540) % 360) - 180
// The slider uses a continuous integer index. The display calendar has no 0.
export const serial = (year: number) => (year < 0 ? year + 1 : year)
export const calendar = (index: number) => (index <= 0 ? index - 1 : index)
export const stepYear = (year: number, by: number) => clamp(calendar(serial(year) + by), first, last)
export const active = (row: BorderEntry, year: number) => row.from <= year && year <= row.to
export const byRank = (a: Battle, b: Battle) => b.rank - a.rank || a.year - b.year
export const byArea = (a: BorderEntry, b: BorderEntry) => b.area - a.area

const colors: Record<string, string> = palette
export const colorOf = (name: string) => colors[name] ?? '#91a995'
export const coord = (n: number, axis: 'lat' | 'lon') =>
  Math.abs(n).toFixed(2) + '° ' + (axis === 'lat' ? (n < 0 ? 'S' : 'N') : n < 0 ? 'W' : 'E')
