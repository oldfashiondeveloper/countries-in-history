import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

function load(relativePath) {
  return JSON.parse(readFileSync(new URL(relativePath, import.meta.url), 'utf8'))
}

const entries = load('../public/data/highlights.json')
const battles = load('../public/data/battles/index.json')
const index = new Map(battles.map((row) => [row.id, row]))

for (const [id, { zh, en, url }] of Object.entries(entries)) {
  const battle = index.get(id)
  assert.ok(battle, `Unknown battle ${id}`)
  const count = zh.match(/\p{Script=Han}/gu)?.length ?? 0
  assert.ok(count >= 40 && count <= 80, `Check Chinese text length for ${id}`)
  assert.ok(en.length && !/\p{Script=Han}/u.test(en), `Check English text for ${id}`)
  assert.ok(
    [en, zh].every((text) => text.includes(String(Math.abs(battle.year)))),
    `Check year for ${id}`,
  )
  assert.equal(new URL(url).protocol, 'https:', `Check source for ${id}`)
}

const featured = battles
  .filter((row) => row.year === 1942)
  .sort((a, b) => b.rank - a.rank)
  .slice(0, 10)
for (const { id } of featured) {
  assert.ok(entries[id], `Missing a featured battle from 1942: ${id}`)
}
console.log(`Validated ${Object.keys(entries).length} bilingual battle summaries.`)
