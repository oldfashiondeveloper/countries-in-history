import { geoContains } from 'd3-geo'
import assert from 'node:assert/strict'
import { readFileSync as read } from 'node:fs'
const data = (path) => JSON.parse(read('public/data/' + path + '.json', 'utf8'))
const events = data('battles/index')
const names = data('names')
const index = data('borders/index')
assert.equal(events.length, 22167)
assert.equal(new Set(events.map((e) => e.id)).size, events.length)
for (const e of events) {
  assert.ok(
    /^(Q\d+|H[a-f0-9]{12})$/.test(e.id) &&
      e.name &&
      Number.isInteger(e.year) &&
      e.year >= -3400 &&
      e.year <= 2024 &&
      e.year,
  )
  if (e.id.startsWith('H')) assert.equal(new URL(e.source).protocol, 'https:')
  assert.ok(
    ['war', 'battle', 'siege', 'campaign', 'transfer', 'capture', 'legend', 'milestone', 'birth'].includes(
      e.kind || 'battle',
    ),
  )
  assert.ok(!e.end || e.end >= e.year)
  assert.ok(
    Number.isFinite(e.lon) && Math.abs(e.lon) <= 180 && Number.isFinite(e.lat) && Math.abs(e.lat) <= 90,
  )
  assert.equal(typeof e.approx, 'boolean')
}
for (const row of index) {
  assert.ok(names[row.name], row.name)
  for (const member of row.memberOf.split(';').filter(Boolean)) assert.ok(names[member.trim()], member)
}
for (const [battle, date] of [
  ['Battle of Thermopylae', -480],
  ['Battle of Red Cliffs', 208],
  ['Battle of Waterloo', 1815],
  ['Battle of Stalingrad', 1942],
]) {
  assert.ok(events.some((e) => e.name === battle && e.year === date && e.zh))
}
console.log('Event identifiers, coordinates, dates, sample battles and polity translations verified.')

const claims = data('claims')
assert.equal(claims.filter((c) => !c.parties).length, 34)
const disputed = claims.filter((c) => c.parties)
assert.equal(disputed.length, 35)
assert.ok(
  disputed.every(
    (c) => new Set(c.parties).size >= 2 && (!c.administrator || c.parties.includes(c.administrator)),
  ),
)
assert.ok(disputed.some((c) => c.parties.length === 3))
assert.equal(disputed.find((c) => c.name === 'Tartupaluk (Hans Island)').to, 2021)
assert.equal(events.filter((e) => e.kind === 'milestone').length, 167)
assert.equal(events.filter((e) => e.kind === 'birth').length, 181)
for (const [name, year] of [
  ['Albert Einstein', 1879],
  ['Leonardo da Vinci', 1452],
  ['Mahatma Gandhi', 1869],
]) {
  assert.ok(events.some((e) => e.name === name && e.year === year && e.kind === 'birth' && e.source))
}
assert.ok(
  events.some((e) => e.kind === 'milestone' && e.year === 570 && e.uncertain && e.name.includes('Muhammad')),
)
assert.equal(new Set(claims.map((c) => c.id)).size, claims.length)
const contains = (c, point) => geoContains({ type: 'MultiPolygon', coordinates: c.coordinates }, point)
for (const c of claims) {
  assert.ok(c.id < 0 && c.to >= c.from && c.area > 0 && c.source.startsWith('https://'))
  assert.ok(contains(c, [c.lon, c.lat]), c.name)
}
for (const [y, x, lat, name] of [
  [2024, -13.2, 27.14, 'Western Sahara'],
  [2024, -15.95, 23.7, 'Western Sahara'],
  [2024, 79.4, 35.1, 'Aksai Chin'],
  [2024, 34.24899, 45.29926, 'Crimea and Sevastopol'],
  [2024, -59.41541, 4.86226, 'Essequibo'],
  [1750, -95.99, 41.26, 'French Louisiana'],
  [1770, -95.99, 41.26, 'Spanish Louisiana'],
  [1750, -73.57, 45.5, 'Canada (New France)'],
  [1800, -79.38, 43.66, 'Upper Canada'],
  [1800, -73.57, 45.5, 'Lower Canada'],
  [1856, -79.38, 43.66, 'Province of Canada'],
  [1856, -97.14, 49.9, "Rupert's Land"],
  [1872, -123.12, 49.28, 'Dominion of Canada'],
])
  assert.ok(
    claims.some((c) => c.name === name && c.from <= y && y <= c.to && contains(c, [x, lat])),
    y + ' ' + name,
  )
for (const [id, year] of [
  ['Q17030515', -230],
  ['Q15926015', -228],
  ['Q15941779', -225],
  ['Q17030506', -223],
  ['Q17030514', -222],
  ['Q17030525', -221],
]) {
  const e = events.find((b) => b.id === id)
  assert.equal(e.end ?? e.year, year)
  assert.ok(e.source && e.warZh)
}
const palette = JSON.parse(read('src/colors.json', 'utf8'))
assert.ok(new Set(Object.values(palette)).size > 600)
for (const item of claims.filter((c) => !c.parties)) assert.ok(palette[item.name])
assert.notEqual(palette['Spanish Louisiana'], palette['Northern New Spain'])
assert.notEqual(palette['Han Dynasty'], palette.Xianbei)
console.log('Verified colonial claims, campaigns and color palette.')

assert.match(events.find((e) => e.id === 'Q4871983').war, /Epirus/)
assert.equal(
  events.filter((e) => e.warZh === JSON.parse(read('scripts/supplement-labels.json', 'utf8')).alexander)
    .length,
  49,
)

const greek = events.filter((e) => e.collection?.startsWith('greece_'))
assert.equal(greek.length, 266)
assert.ok(greek.every((e) => e.zh && e.name && e.source?.startsWith('https://')))
const epic = greek.find((e) => e.id === 'Q42937')
assert.equal(epic.kind, 'legend')
assert.deepEqual([epic.year, epic.end], [-1194, -1184])
assert.ok(epic.approx)

for (const [key, total] of Object.entries({
  rome_punic: 113,
  rome_republic: 22,
  rome_gaul: 41,
  rome_empire: 85,
  islam_expansion: 135,
})) {
  const group = events.filter((e) => e.collection === key)
  assert.equal(group.length, total)
  assert.ok(group.every((e) => e.zh && e.source?.startsWith('https://')))
}
const britain = events.find((e) => e.id === 'Q742306')
assert.deepEqual([britain.year, britain.end], [-55, -54])
const gallic = events.filter((e) => e.war === 'Gallic War')
for (let year = -58; year <= -51; year++) assert.ok(gallic.some((e) => e.year === year))
