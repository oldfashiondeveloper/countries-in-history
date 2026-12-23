import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'

const read = (file) => readFileSync(new URL('../' + file, import.meta.url), 'utf8')
const json = (file) => JSON.parse(read(file))
const languages = Object.keys(json('src/locales/languages.json'))
const events = json('public/data/battles/index.json')
const highlights = json('public/data/highlights.json')
const lines = (text) => text.replace(/\r?\n$/, '').split(/\r?\n/).length

function leaves(value, path = '') {
  if (typeof value === 'string') {
    assert.ok(value.trim(), 'Empty translation at ' + path)
    return [path]
  }
  assert.ok(value && typeof value === 'object', 'Missing text at ' + path)
  return Object.entries(value).flatMap(([key, child]) => leaves(child, path + '/' + key))
}

function sameKeys(actual, expected, file) {
  const keys = new Set(actual)
  const required = new Set(expected)
  for (const key of required) assert.ok(keys.has(key), file + ' missing ' + key)
  for (const key of keys) assert.ok(required.has(key), file + ' unexpected ' + key)
}

for (const code of languages) {
  test(code + ' interface, FAQ and summaries match English', () => {
    const file = 'src/locales/' + code + '.json'
    const source = read('src/locales/en.json')
    const text = read(file)
    const locale = JSON.parse(text)
    assert.equal(lines(text), lines(source), file + ' line count')
    sameKeys(leaves(locale), leaves(JSON.parse(source)), file)
    sameKeys(Object.keys(locale.summaries), Object.keys(highlights), file)
    for (const placeholder of ['{count}', '{polities}'])
      assert.ok(locale.info.desc.includes(placeholder), file + ' missing ' + placeholder)
    for (const placeholder of ['{snapshots}', '{records}'])
      assert.ok(locale.info.items[1][1].includes(placeholder), file + ' missing ' + placeholder)
    if (code === 'en' || code === 'zh') {
      for (const [id, record] of Object.entries(highlights))
        assert.equal(locale.summaries[id], record[code], file + ' stale summary ' + id)
    }
  })

  test(code + ' has one nonempty title for every event ID', () => {
    const file = 'public/data/labels/' + code + '.json'
    const text = read(file)
    const names = JSON.parse(text)
    assert.equal(lines(text), events.length + 2, file + ' must contain one title per line')
    sameKeys(
      Object.keys(names),
      events.map((e) => e.id),
      file,
    )
    for (const { id, name, zh } of events) {
      const value = names[id]
      assert.ok(typeof value === 'string' && value.trim() && !/[\r\n]/.test(value), file + ' invalid ' + id)
      assert.doesNotMatch(value, /[⁇�]|__\w+__|^(?:null|undefined|TBD|TODO)$/i, file + ' placeholder ' + id)
      if (code === 'zh') assert.match(value, /\p{Script=Han}/u, file + ' missing translation ' + id)
      if (code === 'en') assert.equal(value, name, id)
      if (code === 'zh' && zh) assert.equal(value, zh, id)
      if (code !== 'en' && /^(Battle of |Siege of )/i.test(name))
        assert.notEqual(value, name, file + ' untranslated ' + id)
    }
  })
}

test('Every regional label and dispute party has a translation', () => {
  const borders = json('public/data/borders/index.json')
  const claims = json('public/data/claims.json')
  const labels = json('scripts/claim-labels.json')
  const context = json('public/data/label-context.json')
  context.zh = json('public/data/names.json')
  const regions = new Set(borders.filter((b) => b.region).map((b) => b.name))
  for (const code of languages) {
    if (code !== 'en') for (const name of regions) assert.ok(context[code][name], code + ' ' + name)
    for (const claim of claims.filter((c) => c.parties))
      for (const name of [claim.name, ...claim.parties]) {
        assert.ok(labels[code]['_dispute:' + name], code + ' ' + name)
      }
    const locale = json('src/locales/' + code + '.json')
    assert.ok(locale.info.items.at(-1)[1].includes('{repo}'))
    assert.ok(locale.dict.birthTitle.includes('{name}'))
  }
})
