import assert from 'node:assert/strict'
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { parseEnv } from 'node:util'

const read = (path) => readFileSync('dist/' + path, 'utf8')
const sitemap = read('sitemap.xml')
const pages = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => new URL(m[1]))
assert.equal(new Set(pages.map((p) => p.href)).size, 682)
assert.ok(read('robots.txt').includes('Sitemap: ' + pages[0].href + 'sitemap.xml'))
for (const url of pages) {
  const file = url.pathname.slice(pages[0].pathname.length) + 'index.html'
  const page = read(file)
  assert.doesNotMatch(page, /\{(?:polities|records|snapshots|count)\}/, file)
  assert.ok(page.includes('<link rel="canonical" href="' + url.href + '">'), file)
  assert.ok(page.includes('hreflang="zh-Hans"') && page.includes('hreflang="en"'))
  assert.ok(page.includes('type="module"') && page.includes('.css'))
  const structured = JSON.parse(page.match(/application\/ld\+json">([^<]+)<\/script>/)[1])
  assert.equal(structured['@graph'][0].url, url.href)
  assert.equal(page.match(/<h1>/g)?.length, 1)
  if (file === 'index.html') {
    assert.match(page, /<title>Country History [^<]+ \| ChronoAtlas<\/title>/)
    assert.match(page, /<h1>Country History [^<]+<\/h1>/)
    assert.match(page, /<meta name="description" content="Explore country history /)
    assert.match(page, /property="og:title" content="Country History /)
    const website = structured['@graph'].find((item) => item['@type'] === 'WebSite')
    assert.equal(website.name, 'Country History')
    assert.equal(website.alternateName, 'ChronoAtlas')
    assert.equal(website.url, url.href)
  }
  assert.equal(structured['@graph'][1].mainEntity.length, 9)
  assert.match(
    structured['@graph'][1].mainEntity.at(-1).acceptedAnswer.text,
    /oldfashiondeveloper\/countries-in-history.*PR/,
  )
  assert.equal(page.match(/<link rel="alternate"/g).length, 12)
  assert.ok(page.includes('https://github.com/oldfashiondeveloper/countries-in-history'))
  assert.ok(page.includes('MIT-NO-Claude') && !page.includes('undefined'))
  assert.ok(!page.includes('{count}'))
  if (file.includes('battles/')) {
    assert.ok(page.includes('data-battle="Q'))
    assert.equal(structured['@graph'][0]['@type'], 'Article')
  }
  for (const link of page.matchAll(/(?:href|src)="(\/[^"]+)"/g)) {
    const local = new URL(link[1], url).pathname.slice(pages[0].pathname.length)
    assert.ok(existsSync('dist/' + local), link[1])
  }
}
assert.deepEqual(
  gunzipSync(readFileSync('dist/data/battles/events.bin')),
  readFileSync('public/data/battles/index.json'),
)
// A populated title file is only useful if the runtime will actually use it.
const events = JSON.parse(gunzipSync(readFileSync('dist/data/battles/events.bin')))
const languages = JSON.parse(readFileSync('src/locales/languages.json', 'utf8'))
for (const code of Object.keys(languages)) {
  const titles = JSON.parse(readFileSync('public/data/labels/' + code + '.json', 'utf8'))
  const { names } = JSON.parse(gunzipSync(readFileSync('dist/data/locale/' + code + '.bin')))
  for (const event of events) {
    const text = (code === 'zh' && event.zh) || names[event.id] || event.name
    assert.equal(text, titles[event.id], 'Incorrect bundled title for ' + code + ' ' + event.id)
  }
}
console.log('Verified all event names in', Object.keys(languages).length, 'production locales.')
const revisions = readdirSync('dist/releases')
assert.equal(revisions.length, 1)
assert.match(revisions[0], /^[0-9a-f]{16}$/)
for (const name of readdirSync('dist/data', { recursive: true }).filter((name) => name.endsWith('.bin'))) {
  const versioned = 'dist/releases/' + revisions[0] + '/data/' + name
  assert.ok(readFileSync(versioned).equals(readFileSync('dist/data/' + name)), versioned)
}
const secrets = existsSync('.env')
  ? Object.entries(parseEnv(readFileSync('.env', 'utf8')))
      .filter(([k, v]) => k.startsWith('CLOUDFLARE_') && v.length > 7)
      .map(([, v]) => v)
  : []
for (const file of readdirSync('dist', { recursive: true, withFileTypes: true })) {
  if (!file.isFile()) continue
  assert.ok(!file.name.startsWith('.'))
  const buffer = readFileSync(file.parentPath + '/' + file.name)
  assert.ok(!secrets.some((value) => buffer.includes(value)), 'Unexpected credentials in the static bundle')
}
console.log('Validated all 682 HTML pages, SEO metadata, local links and bundled files.')
