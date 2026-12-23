// Runtime verification against the exported data. Requires Node >= 22.
import { readFile } from 'node:fs/promises'
import assert from 'node:assert/strict'
import { stripTypeScriptTypes } from 'node:module'
import { geoArea, geoContains } from 'd3-geo'

// Let the browser loader read the exact static bytes through a local fetch substitute.
// Use an absolute specifier when importing the TS module from a data URL.
const source = (await readFile(new URL('./borders-loader.ts', import.meta.url), 'utf8'))
  .replace('import.meta.env.BASE_URL', JSON.stringify('/atlas/'))
  .replace("'fflate'", JSON.stringify(import.meta.resolve('fflate')))
const { loadBorders, loadBorderIndex } = await import(
  'data:text/javascript;base64,' + Buffer.from(stripTypeScriptTypes(source)).toString('base64')
)
const directory = new URL('../public/data/borders/', import.meta.url)
const requests = []
globalThis.fetch = async (path) => {
  assert.match(path, /^\/atlas\/data\/borders\/(index|\d+)\.bin$/)
  requests.push(path)
  return new Response(await readFile(new URL(path.split('/').pop(), directory)))
}

assert.deepEqual(await loadBorders(0), [])
assert.deepEqual(await loadBorders(2025), [])
assert.deepEqual(await loadBorders(-3401), [])
const index = await loadBorderIndex()
assert.deepEqual(index, JSON.parse(await readFile(new URL('index.json', directory), 'utf8')))
assert.equal(index.length, 12291)
assert.equal(new Set(index.map((r) => r.name)).size, 1822)
const years = [...new Set(index.map((r) => r.from))].sort((a, b) => a - b)
assert.equal(years.length, 695)
let vertices = 0
const visited = new Set()
const outside = []
for (let year = -3400; year <= 2024; year++) {
  if (!year) continue
  const rows = await loadBorders(year)
  assert.ok(rows.length > 0)
  assert.equal(new Set(rows.map((r) => r.name)).size, rows.length)
  assert.ok(rows.every((row) => row.from <= year && year <= row.to))
  if (!years.includes(year)) continue
  assert.equal(Math.max(...rows.map((r) => r.from)), year)
  for (const row of rows) {
    if (visited.has(row.id)) continue
    visited.add(row.id)
    const feature = { type: 'MultiPolygon', coordinates: row.coordinates }
    const area = geoArea(feature)
    assert.ok(area > 0 && area < 1.5, `Invalid area for ${row.name} ${year}: ${area} sr`)
    if (!geoContains(feature, [row.lon, row.lat])) outside.push([row.name, row.from])
    for (const polygon of row.coordinates) {
      for (const ring of polygon) {
        vertices += ring.length
        assert.ok(ring.length >= 4)
        assert.deepEqual(ring[0], ring.at(-1))
        let signedArea = 0
        for (let i = 1; i < ring.length; i++) {
          const [x, y] = ring[i],
            [a, b] = ring[i - 1]
          assert.ok(x >= -180 && x <= 180 && y >= -90 && y <= 90 && Math.abs(x - a) < 180)
          assert.ok(Math.hypot(x - a, y - b) < 0.50002, 'Long arc in ' + row.name)
          signedArea += (x - a) * (y + b)
        }
        assert.ok(ring === polygon[0] ? signedArea > 0 : signedArea < 0)
      }
    }
  }
}
assert.equal(visited.size, index.length)
assert.equal(vertices, 3665587)
assert.deepEqual(outside, [])
assert.equal(requests.length, 66)
assert.equal(new Set(requests).size, requests.length)
console.log('Verified 5424 calendar years, 695 start dates,', visited.size, 'records,', vertices, 'vertices.')

// Spot checks against the final browser packs, after all editorial changes.
for (const [year, lon, lat, expected] of [
  [-264, 15.53, 38.17, 'Mamertines'],
  [-213, 15.26, 37.1, 'Syracuse'],
  [-147, 10.32, 36.85, 'Carthage'],
  [-31, 23.73, 37.98, 'Roman Republic'],
  [-27, 29.92, 31.2, 'Roman Empire'],
  [-25, 35.44, 30.32, 'Nabataeans'],
  [165, 44.58, 33.09, 'Parthian Empire'],
  [198, 44.58, 33.09, 'Parthian Empire'],
  [622, 39.61, 24.47, 'Polity of Medina'],
  [624, 39.61, 24.47, 'Polity of Medina'],
  [632, 39.61, 24.47, 'Rashidun Caliphate'],
  [650, 62.18, 37.66, 'Sasanian Empire'],
  [687, 44.39, 32.03, 'Zubayrid Caliphate'],
  [697, 10.16, 36.79, 'Byzantine Empire'],
  [732, 0.69, 47.4, 'Kingdom of the Franks'],
  [750, -4.78, 37.88, 'Umayyad Caliphate'],
  [-1194, 26.239, 39.957, 'Troy'],
  [-1184, 26.239, 39.957, 'Troy'],
  [-1184, 22.75, 37.73, 'Mycenaean Greece'],
  [-490, 23.97, 38.15, 'Classical Athens'],
  [-480, 23.73, 37.98, 'Classical Athens'],
  [-480, 22.43, 37.07, 'Peloponnesian League'],
  [-478, 23.73, 37.98, 'Delian League'],
  [-431, 23.73, 37.98, 'Delian League'],
  [-431, 22.43, 37.07, 'Peloponnesian League'],
  [-431, 27.27, 37.53, 'Delian League'],
  [-404, 23.73, 37.98, 'Peloponnesian League'],
  [-335, 28.04, 38.48, 'Achaemenid Empire'],
  [-334, 28.04, 38.48, 'Macedonian Empire'],
  [-333, 34.89, 36.91, 'Macedonian Empire'],
  [-332, 31.24, 30.05, 'Macedonian Empire'],
  [-332, 44.42, 32.55, 'Achaemenid Empire'],
  [-331, 44.42, 32.55, 'Macedonian Empire'],
  [-331, 48.26, 32.19, 'Macedonian Empire'],
  [-330, 52.89, 29.94, 'Macedonian Empire'],
  [-329, 66.9, 36.76, 'Macedonian Empire'],
  [-329, 66.97, 39.66, 'Macedonian Empire'],
  [-326, 72.83, 33.75, 'Macedonian Empire'],
  [-326, 73.64, 32.82, 'Macedonian Empire'],
  [-325, 68.36, 25.39, 'Macedonian Empire'],
  [-231, 113.74, 34.4, 'Han'],
  [-230, 113.74, 34.4, 'Qin'],
  [-229, 114.49, 36.61, 'Zhao'],
  [-228, 114.49, 36.61, 'Qin'],
  [-226, 116.35, 39.89, 'Qin'],
  [-226, 114.3, 34.82, 'Wei'],
  [-225, 114.3, 34.82, 'Qin'],
  [-223, 116.78, 32.57, 'Qin'],
  [-223, 114.55, 39.83, 'Dai'],
  [-222, 114.55, 39.83, 'Qin'],
  [-222, 118.34, 36.82, 'Qi'],
  [-221, 118.34, 36.82, 'Qin Dynasty'],
  [220, 112.45, 34.61, 'Cao Wei'],
  [221, 104.06, 30.66, 'Shu Han'],
  [224, 113, 23.1, 'Eastern Wu'],
  [263, 104.06, 30.66, 'Cao Wei'],
  [279, 118.78, 32.04, 'Eastern Wu'],
  [280, 118.78, 32.04, 'Western Jin'],
  [1946, 126.64, 45.75, 'Republic of China'],
  [1946, 127.48, 50.24, 'Republic of China'],
  [1946, 125.32, 43.9, 'Republic of China'],
  [1946, 123.4, 41.8, 'Republic of China'],
  [1946, 121.62, 38.92, 'Republic of China'],
  [1946, 121.26, 38.81, 'Republic of China'],
  [1946, 119.75, 49.2, 'Republic of China'],
  [1946, 117.93, 40.97, 'Republic of China'],
  [1946, 131.9, 43.1, 'Union of Soviet Socialist Republics'],
  [1946, 125.75, 39.04, 'Korea (Soviet zone)'],
  [1946, 126.98, 37.55, 'Korea (US zone)'],
  [1947, 126.64, 45.75, 'Republic of China'],
  [1947, 127.48, 50.24, 'Republic of China'],
  [1947, 125.32, 43.9, 'Republic of China'],
  [1947, 123.4, 41.8, 'Republic of China'],
  [1947, 121.62, 38.92, 'Republic of China'],
  [1947, 121.26, 38.81, 'Republic of China'],
  [1947, 119.75, 49.2, 'Republic of China'],
  [1947, 117.93, 40.97, 'Republic of China'],
  [1947, 131.9, 43.1, 'Union of Soviet Socialist Republics'],
  [1947, 125.75, 39.04, 'Korea (Soviet zone)'],
  [1947, 126.98, 37.55, 'Korea (US zone)'],
  [-331, 31.24, 30.05, 'Macedonian Empire'],
  [317, 118.79, 32.06, 'Eastern Jin'],
  [421, 118.79, 32.06, 'Liu Song Dynasty'],
  [1279, 116.4, 39.9, 'Yuan Dynasty'],
  [1279, 46.3, 38.1, 'Ilkhanate'],
  [1279, 66.96, 39.65, 'Chagatai Khanate'],
  [1279, 47.4, 47.2, 'Golden Horde'],
  [1795, -87.63, 41.88, 'United States of America'],
  [1804, -95.99, 41.26, 'United States of America'],
  [1821, -82.45, 27.95, 'United States of America'],
  [1846, -116.2, 43.62, 'United States of America'],
  [1848, -119.81, 39.53, 'United States of America'],
  [1854, -110.97, 32.22, 'United States of America'],
  [1856, -104.99, 39.74, 'United States of America'],
  [1856, -111.89, 40.76, 'United States of America'],
  [1856, -108.5, 45.78, 'United States of America'],
  [1856, -97.52, 35.47, 'United States of America'],
  [1856, -122.33, 47.61, 'United States of America'],
  [1863, -84.39, 33.75, 'Confederate States of America'],
  [1918, 123.43, 41.8, 'Fengtian clique (Zhang Zuolin)'],
  [1919, 117, 36.65, 'Anhui clique (Duan Qirui)'],
  [1922, 117, 36.65, 'Zhili clique (Cao Kun and Wu Peifu)'],
  [1924, 116.4, 39.9, 'Guominjun (Feng Yuxiang)'],
  [1925, 118.78, 32.06, 'Five Provinces (Sun Chuanfang)'],
  [1926, 116.4, 39.9, 'Fengtian clique (Zhang Zuolin)'],
  [1928, 116.4, 39.9, 'Shanxi clique (Yan Xishan)'],
  [1930, 112.55, 37.86, 'Shanxi clique (Yan Xishan)'],
  [1931, 123.43, 41.8, 'Empire of Japan'],
  [1931, 126.64, 45.75, 'Northeastern Army (Zhang Xueliang)'],
  [1932, 126.64, 45.75, 'Manchukuo'],
  [1932, 117.93, 40.97, 'Northeastern Army (Zhang Xueliang)'],
  [1933, 117.93, 40.97, 'Manchukuo'],
  [1937, 112.55, 37.86, 'Empire of Japan'],
  [1945, 123.43, 41.8, 'Republic of China'],
  [1948, 112.55, 37.86, 'Shanxi clique (Yan Xishan)'],
  [1949, 112.55, 37.86, "People's Republic of China"],
  [1949, 103.82, 36.06, "People's Republic of China"],
  [1949, 110.34, 20.03, 'Republic of China'],
  [1921, 102.7, 25.05, 'Yunnan clique (Gu Pinzhen)'],
  [1922, 102.7, 25.05, 'Yunnan clique (Tang Jiyao)'],
  [1936, 102.7, 25.05, 'Yunnan clique (Long Yun)'],
  [1920, 113.27, 23.13, 'Guangdong army (Chen Jiongming)'],
  [1926, 108.31, 22.82, 'New Guangxi clique (Li Zongren and Bai Chongxi)'],
  [1934, 106.71, 26.58, 'Tongzi clique (Wang Jialie)'],
  [1930, 106.55, 29.56, 'Sichuan (Liu Xiang)'],
  [1930, 104.1, 30.6, 'Sichuan (Liu Wenhui)'],
  [1921, 119.3, 26.08, 'Fujian (Li Houji)'],
  [1934, 106.27, 38.47, 'Ningxia (Ma Hongkui)'],
  [1947, 101.78, 36.62, 'Qinghai (Ma Bufang)'],
  [1935, 79.92, 37.1, 'Khotan (Ma Hushan)'],
  [1914, 87.62, 43.82, 'Xinjiang (Yang Zengxin)'],
  [1929, 87.62, 43.82, 'Xinjiang (Jin Shuren)'],
  [1750, 14.25, -6.27, 'Kingdom of Kongo'],
  [1750, 22.85, -8.38, 'Kingdom of Lunda'],
  [1800, 32.58, 0.33, 'Kingdom of Buganda'],
  [1600, 5.62, 6.34, 'Kingdom of Benin'],
  [1200, -90.07, 38.66, 'Cahokia'],
  [1600, -76.7, 37.4, 'Powhatan paramount chiefdom'],
  [1750, -101, 35, 'Comanchería'],
  [700, -89.624, 17.222, 'Tikal'],
  [700, -89.81, 18.105, 'Calakmul'],
  [1500, -98.24, 19.32, 'Tlaxcala'],
  [1500, -91.17, 15.024, 'Kʼicheʼ kingdom'],
  [-2500, -77.52, -10.89, 'Caral–Supe civilization'],
  [400, -78.99, -8.14, 'Moche culture'],
  [700, -68.67, -16.55, 'Tiwanaku state'],
  [700, -74.2, -13.06, 'Wari Empire'],
  [1492, -74.2, 4.8, 'Bacatá chiefdom'],
  [1492, -72.1, 19.69, 'Marién chiefdom'],
  [1917, 116.4, 39.9, 'Republic of China'],
  [1942, 87.62, 43.82, 'Xinjiang (Sheng Shicai)'],
  [1949, 21.01, 52.23, 'Republic of Poland'],
  [1991, 14.43, 50.08, 'Czechoslovakia'],
  [1992, 17.11, 48.15, 'Czechoslovakia'],
  [1993, 17.11, 48.15, 'Slovakia'],
  [1998, 114.17, 22.32, "People's Republic of China"],
  [-2400, 56.75, 23.27, 'Magan (Umm an-Nar culture)'],
  [-1700, 48.32, 29.44, 'Dilmun (Failaka)'],
  [-750, 46.41, 14.72, 'Kingdom of Awsan'],
  [-750, 44.75, 16.167, 'Kingdom of Nashshan'],
  [-500, 45.76, 14.91, 'Early Qataban'],
  [-300, 37.92, 26.64, 'Kingdom of Lihyan'],
  [50, 54.02, 12.59, 'Socotra under Hadhramaut'],
  [100, 48.34, 14.03, 'Qana (port of Hadhramaut)'],
  [300, 54.43, 17.04, 'Sumhuram and the frankincense coast'],
  [570, 39.83, 21.42, 'Quraysh of Mecca'],
  [570, 39.61, 24.47, 'Yathrib oasis'],
  [570, 46.71, 24.63, 'Banu Hanifa in Yamama'],
  ...[-120, -113, -108, -104, -98].flatMap((x) => [
    [2024, x, 48.96, 'United States of America'],
    [2024, x, 49.04, 'Canada'],
  ]),
  [1795, -91.07, 43.28, 'United States of America'],
  [2024, 46.75, 39.82, 'Republic of Azerbaijan'],
]) {
  const entries = await loadBorders(year)
  const owners = entries.filter((row) =>
    geoContains({ type: 'MultiPolygon', coordinates: row.coordinates }, [lon, lat]),
  )
  assert.deepEqual(
    owners.map((row) => row.name),
    [expected],
    year + ' ' + expected,
  )
}
console.log('Verified editorial reference locations in the production data.')

// Test the previous sides of treaty boundaries and later acquisitions.
for (const [year, lon, lat] of [
  [1802, -95.99, 41.26],
  [1820, -82.45, 27.95],
  [1845, -116.2, 43.62],
  [1847, -119.81, 39.53],
  [1853, -110.97, 32.22],
  [1856, -149.9, 61.22],
  [1856, -157.86, 21.31],
  [1856, -106.49, 31.35],
  [1856, -104.6, 50.45],
]) {
  const us = (await loadBorders(year)).find((row) => row.name === 'United States of America')
  assert.equal(
    geoContains({ type: 'MultiPolygon', coordinates: us.coordinates }, [lon, lat]),
    false,
    String(year),
  )
}

// Validate both sides of every curated transition using the shipped map packs.
const changes = JSON.parse(await readFile(new URL('../src/changes.json', import.meta.url)))
const linked = new Set()
const events = new Map(
  JSON.parse(await readFile(new URL('../public/data/battles/index.json', import.meta.url))).map((e) => [
    e.id,
    e,
  ]),
)
for (const change of changes) {
  const { year, lon, lat, from, to, ids } = change
  assert.notEqual(from, to)
  assert.ok(ids.length)
  for (const id of ids) {
    const event = events.get(id)
    assert.ok(event && event.year <= year && year <= (event.end ?? event.year) + 1, id)
    assert.ok(!linked.has(id), id)
    linked.add(id)
  }
  for (const [date, name] of [
    [year - 1, from],
    [year, to],
  ]) {
    const matches = (await loadBorders(date)).filter((r) =>
      geoContains({ type: 'MultiPolygon', coordinates: r.coordinates }, [lon, lat]),
    )
    assert.deepEqual(
      matches.map((r) => r.name),
      name ? [name] : [],
      date + ' ' + lon + ' ' + lat,
    )
  }
}
console.log('Verified', changes.length, 'regional changes linked to', linked.size, 'events.')

for (const [year, lon, lat, polity] of [
  [-55, -0.12, 51.51, 'Roman Republic'],
  [-54, 1.3, 51.15, 'Roman Republic'],
  [-53, 4.5, 47.54, 'Roman Republic'],
  [-52, 1.68, 44.95, 'Roman Republic'],
  [629, 39.83, 21.42, 'Polity of Medina'],
  [732, 0.69, 47.4, 'Umayyad Caliphate'],
]) {
  const row = (await loadBorders(year)).find((r) => r.name === polity)
  assert.ok(row)
  assert.ok(
    !geoContains({ type: 'MultiPolygon', coordinates: row.coordinates }, [lon, lat]),
    polity + ' ' + year,
  )
}
