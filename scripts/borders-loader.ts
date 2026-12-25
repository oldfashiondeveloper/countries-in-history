import { gunzipSync, strFromU8 } from 'fflate'

export interface BorderEntry {
  id: number
  name: string
  from: number
  to: number
  area: number
  lon: number
  lat: number
  qid: string
  wiki: string
  memberOf: string
  region?: 'core' | 'culture' | 'warlord'
  reference?: string
  /** First pack containing this record. Long intervals may span several packs. */
  chunk: number
}

export interface Border extends BorderEntry {
  /** MultiPolygon in longitude, latitude order. Exterior rings clockwise for d3. */
  coordinates: number[][][][]
}

type DeltaPolygon = number[][]
type Pack = Record<number, DeltaPolygon[]>

const cache = new Map<number, Promise<Pack>>()
const decoded = new WeakMap<DeltaPolygon[], number[][][][]>()
const packStarts: number[] = []
let index: Promise<BorderEntry[]> | undefined

type Download = (path: string) => Promise<Uint8Array>

async function read<T>(file: string | number, download?: Download): Promise<T> {
  if (download) {
    const bytes = await download(`data/borders/${file}.bin`)
    return JSON.parse(strFromU8(gunzipSync(bytes)))
  }
  const response = await fetch(`${import.meta.env.BASE_URL}data/borders/${file}.bin`)
  if (!response.ok) throw new Error(`Borders ${file} (HTTP ${response.status})`)
  const compressed = new Uint8Array(await response.arrayBuffer())
  return JSON.parse(strFromU8(gunzipSync(compressed)))
}

export function loadBorderIndex(download?: Download): Promise<BorderEntry[]> {
  index ??= read<BorderEntry[]>('index', download)
    .then((rows) => {
      for (const { chunk, from } of rows) packStarts[chunk] = Math.min(packStarts[chunk] ?? Infinity, from)
      return rows
    })
    .catch((error) => {
      index = undefined
      throw error
    })
  return index
}

function loadPack(chunk: number, download?: Download): Promise<Pack> {
  let result = cache.get(chunk)
  if (!result) {
    result = read<Pack>(chunk, download).catch((error) => {
      if (cache.get(chunk) === result) cache.delete(chunk)
      throw error
    })
  }
  // Only hold the last three packs. Evicting a pack releases decoded rings too.
  cache.delete(chunk)
  cache.set(chunk, result)
  if (cache.size > 3) cache.delete(cache.keys().next().value!)
  return result
}

function coordinates(polygons: DeltaPolygon[]): number[][][][] {
  const known = decoded.get(polygons)
  if (known) return known
  const result = polygons.map((polygon) =>
    polygon.map((deltas) => {
      const ring = []
      let x = 0,
        y = 0
      for (let i = 0; i < deltas.length; i += 2) {
        x += deltas[i]!
        y += deltas[i + 1]!
        ring.push([x / 100_000, y / 100_000])
      }
      return ring
    }),
  )
  decoded.set(polygons, result)
  return result
}

/** Years are inclusive, with -1 immediately preceding 1. Reuse coordinates as read-only. */
export async function loadBorders(year: number, download?: Download): Promise<Border[]> {
  if (!Number.isInteger(year) || year === 0 || year < -3400 || year > 2024) return []
  const rows = (await loadBorderIndex(download)).filter((row) => row.from <= year && year <= row.to)
  const chunk = Math.max(...rows.map((row) => row.chunk))
  const pack = await loadPack(chunk, download)
  return rows.map((row) => ({ ...row, coordinates: coordinates(pack[row.id]!) }))
}

// Warm the first snapshot of the next chronological pack, including decoded rings.
export async function prefetchNextBorders(year: number, download?: Download) {
  const next = packStarts.findIndex((start) => start > year)
  if (next < 0 || cache.has(next)) return
  try {
    await loadBorders(packStarts[next], download)
  } catch {
    // loadPack evicts failed requests so normal navigation can retry.
  }
}
