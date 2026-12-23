import { createHash } from 'node:crypto'
import { defineConfig, loadEnv } from 'vite'
import { readFileSync, mkdirSync, writeFileSync, readdirSync, statSync } from 'node:fs'
import { resolve } from 'node:path'
import { gzipSync } from 'node:zlib'
import { locales, languages, tag, prefix, dateLabel, type Language } from './src/languages.ts'
import { translate } from './src/info.ts'
import type { Battle } from './src/model'

const data = readFileSync('public/data/battles/index.json')
const battles: Battle[] = JSON.parse(data.toString())
const load = (path: string) => JSON.parse(readFileSync(path, 'utf8'))
interface Translation {
  dict: Record<string, string>
  info: Parameters<typeof translate>[0]
  summaries: Record<string, string>
}
const translations = new Map<Language, Translation>()
const borderIndex: { name: string; from: number }[] = load('public/data/borders/index.json')
const polityCount = new Set(borderIndex.map((row) => row.name)).size
const snapshotCount = new Set(borderIndex.map((row) => row.from)).size
const regionalAliases = Object.fromEntries(
  borderIndex.filter((row) => 'region' in row).map((row) => [row.name, '']),
)
const chineseNames = load('public/data/names.json')
for (const name in regionalAliases) regionalAliases[name] = chineseNames[name]
const claimLabels = load('scripts/claim-labels.json')
const context = load('public/data/label-context.json')
const dictionaries = new Map<Language, Record<string, string>>()
for (const code of locales) {
  translations.set(code, load('src/locales/' + code + '.json'))
  const names = code === 'zh' ? chineseNames : context[code]
  // Keep English and existing Chinese titles in the shared event pack only.
  const titles = code === 'en' ? {} : load('public/data/labels/' + code + '.json')
  if (code === 'zh') for (const e of battles) if (e.zh) delete titles[e.id]
  dictionaries.set(code, { ...names, ...titles, ...claimLabels[code] })
}
const highlights: Record<string, { en: string; zh: string; url: string }> = JSON.parse(
  readFileSync('public/data/highlights.json', 'utf8'),
)
const featured = battles.filter((b) => Object.hasOwn(highlights, b.id))
const escape = (s: string) => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;')
const plain = (s: string) => s.replace(/<[^>]+>/g, '')
const slug = (b: Battle) =>
  'battles/' +
  b.name
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/-$/, '') +
  '/'
const paths = new Map(featured.map((b) => [slug(b), b]))
if (paths.size !== featured.length) throw Error('Collision in battle URLs')

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'SITE_')
  const site = new URL((env.SITE_URL || 'https://countryhistory.org').replace(/\/+$/, '') + '/')
  const base = site.pathname
  const en = site.href
  const robots = 'User-agent: *\nAllow: /\nSitemap: ' + en + 'sitemap.xml\n'
  const alternates = (suffix: string, xml = false) =>
    [...locales, 'x-default' as const]
      .map((code) => {
        const attrs = `rel="alternate" hreflang="${code === 'x-default' ? code : tag(code)}" href="${en + (code === 'x-default' ? '' : prefix(code)) + suffix}"`
        return xml ? '<xhtml:link ' + attrs + '/>' : '<link ' + attrs + '>'
      })
      .join('')
  const sitemap =
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">' +
    ['', ...paths.keys()]
      .flatMap((p) =>
        locales.map((code) => `<url><loc>${en + prefix(code) + p}</loc>${alternates(p, true)}</url>`),
      )
      .join('\n') +
    '</urlset>\n'
  const files: Record<string, Buffer | string> = {
    'robots.txt': robots,
    'license.txt': readFileSync('LICENSE'),
    'sitemap.xml': sitemap,
    'data/battles/events.bin': gzipSync(data, { level: 9 }),
    'data/claims.bin': gzipSync(readFileSync('public/data/claims.json'), { level: 9 }),
  }
  function summary(code: Language, id: string) {
    return translations.get(code)!.summaries[id]
  }
  for (const code of locales) {
    const records = Object.fromEntries(
      Object.entries(highlights).map(([id, h]) => [id, { summary: summary(code, id), url: h.url }]),
    )
    files['data/locale/' + code + '.bin'] = gzipSync(
      JSON.stringify({ names: dictionaries.get(code), highlights: records }),
      { level: 9 },
    )
  }
  // Deploy one content-addressed namespace for every mutually dependent
  // binary. Keep the original paths for existing links and older clients.
  const binaries = Object.entries(files).filter(([key]) => key.endsWith('.bin'))
  for (const file of readdirSync('public/data/borders').sort()) {
    if (file.endsWith('.bin'))
      binaries.push(['data/borders/' + file, readFileSync('public/data/borders/' + file)])
  }
  const digest = createHash('sha256')
  for (const [path, bytes] of binaries) digest.update(path).update(String(bytes.length)).update(bytes)
  const dataPrefix = 'releases/' + digest.digest('hex').slice(0, 16) + '/'
  for (const [path, bytes] of binaries) files[dataPrefix + path] = bytes

  function render(code: Language, entry?: Battle) {
    const zh = code === 'zh'
    const suffix = entry ? slug(entry) : ''
    const url = en + prefix(code) + suffix
    const locale = tag(code)
    const home = base + prefix(code)
    const translation = translations.get(code)!
    const number = battles.length.toLocaleString(locale)
    const copy = translate(translation.info, {
      count: number,
      records: borderIndex.length.toLocaleString(locale),
      snapshots: snapshotCount.toLocaleString(locale),
      polities: polityCount.toLocaleString(locale),
    })
    const date = (n: number) => dateLabel(code, n, translation?.dict.bce || 'BC')
    const name = (e: Battle) => escape((zh && e.zh) || dictionaries.get(code)![e.id] || e.name)
    const caution =
      entry?.kind === 'legend' ? ' · ' + (translation?.dict.traditional || 'Traditional dates') : ''
    const heading = entry
      ? name(entry) + caution + ' · ' + date(entry.year) + (entry.end ? ' – ' + date(entry.end) : '')
      : copy.heading
    const title = entry ? heading + ' | Country History' : copy.title
    const desc = entry ? summary(code, entry.id) : copy.desc
    const jsonld = {
      '@context': 'https://schema.org',
      '@graph': [
        entry
          ? {
              '@type': 'Article',
              headline: plain(heading),
              description: desc,
              inLanguage: locale,
              url,
              citation: highlights[entry.id].url,
            }
          : {
              '@type': 'WebApplication',
              name: 'Country History',
              alternateName: 'ChronoAtlas',
              url,
              description: desc,
              applicationCategory: 'EducationalApplication',
              operatingSystem: 'Any',
              inLanguage: locale,
            },
        {
          '@type': 'FAQPage',
          mainEntity: copy.items.map(([name, answer]) => ({
            '@type': 'Question',
            name,
            acceptedAnswer: { '@type': 'Answer', text: plain(answer) },
          })),
        },
        ...(!entry && code === 'en'
          ? [
              {
                '@type': 'WebSite',
                name: 'Country History',
                alternateName: 'ChronoAtlas',
                url: en,
              },
            ]
          : []),
      ],
    }
    const meta = `<title>${title}</title><meta name="description" content="${escape(desc)}">
      <link rel="canonical" href="${url}">${alternates(suffix)}
      ${code !== 'en' ? '<script type="application/json" id="translation">' + JSON.stringify(translation.dict).replaceAll('<', '\\u003c') + '</script>' : ''}
      <meta property="og:site_name" content="Country History"><meta property="og:type" content="${entry ? 'article' : 'website'}"><meta property="og:url" content="${url}">
      <meta property="og:title" content="${title}"><meta property="og:description" content="${escape(desc)}">
      <script type="application/ld+json">${JSON.stringify(jsonld).replaceAll('<', '\\u003c')}</script>`
    const years = [-1194, -490, -216, 208, 1066, 1279, 1600, 1815, 1942]
    const picks = years
      .map((y) => featured.find((b) => b.year === y && b !== entry))
      .filter((b): b is Battle => !!b)
    const links = (entries: Battle[]) =>
      entries.map((e) => `<a href="${home + slug(e)}">${name(e)}</a>`).join('')
    const moments = entry
      ? ''
      : '<nav><h2>' +
        translation.dict.milestone +
        '</h2><div>' +
        battles
          .filter(
            (e) =>
              e.kind === 'milestone' &&
              [-221, -6, 570, 622, 1494, 1803, 1912, 1949, 1957, 1989].includes(e.year),
          )
          .map((e) => `<a href="${home}?event=${e.id}">${name(e)}</a>`)
          .join('') +
        '</div></nav>'
    const info = `<article id="faq"><h1>${heading}</h1><p>${escape(desc)}</p>
      ${entry ? `<p><a href="${escape(highlights[entry.id].url)}" rel="noopener" target="_blank">${translation?.dict.source || 'Reference'} ↗</a> · <a href="${home}">${copy.heading}</a></p>` : ''}
      <nav><h2>${copy.explore}</h2><div>${links(picks)}</div>
      <details><summary>${translation?.info.more || 'More battles'}</summary><div>${links(featured.filter((e) => !picks.includes(e) && e !== entry))}</div></details></nav>
      ${moments}<h2>${copy.faq}</h2>${copy.items.map(([q, a]) => `<details><summary>${q}</summary><p>${a}</p></details>`).join('')}
      <footer><span>Country History · ChronoAtlas</span>${locales.map((c) => `<a href="${base + prefix(c) + suffix}" lang="${tag(c)}">${languages[c]}</a>`).join('')}<a href="#atlas">${copy.top} ↑</a></footer></article>`
    return { meta, info }
  }
  return {
    base,
    define: {
      __REGIONAL_ALIASES__: JSON.stringify(regionalAliases),
      __DATA_PREFIX__: JSON.stringify(dataPrefix),
      __ASSET_BYTES__: JSON.stringify({
        'maps/world.webp': statSync('public/maps/world.webp').size,
        'maps/world-small.webp': statSync('public/maps/world-small.webp').size,
        ...Object.fromEntries(binaries.map(([path, bytes]) => [path, bytes.length])),
      }),
    },
    build: { target: 'es2022', rolldownOptions: { input: ['index.html'] } },
    plugins: [
      {
        name: 'atlas-static',
        configureServer(server) {
          server.middlewares.use(async (req, res, next) => {
            const key = req.url?.split('?')[0].slice(base.length) || ''
            const code = locales.find((c) => c !== 'en' && key.startsWith(prefix(c))) ?? 'en'
            const page = key.slice(prefix(code).length)
            const battle = paths.get(page)
            if (battle || (code !== 'en' && (page === '' || page === 'index.html'))) {
              let template = readFileSync('index.html', 'utf8').replace('lang="en"', `lang="${tag(code)}"`)
              if (battle) template = template.replace('id="atlas"', `id="atlas" data-battle="${battle.id}"`)
              res.setHeader('Content-Type', 'text/html; charset=utf-8')
              res.end(await server.transformIndexHtml(base + 'index.html', template))
              return
            }
            if (!Object.hasOwn(files, key)) return next()
            res.setHeader(
              'Content-Type',
              key.endsWith('.bin')
                ? 'application/octet-stream'
                : key.endsWith('.xml')
                  ? 'application/xml'
                  : 'text/plain',
            )
            res.end(files[key])
          })
        },
        generateBundle() {
          for (const [fileName, source] of Object.entries(files))
            this.emitFile({ type: 'asset', fileName, source })
        },
        transformIndexHtml(html) {
          const id = html.match(/data-battle="(Q\d+)"/)?.[1]
          const { meta, info } = render(
            locales.find((code) => html.includes(`<html lang="${tag(code)}"`)) ?? 'en',
            featured.find((e) => e.id === id),
          )
          return html.replace('<!--meta-->', meta).replace('<!--articles-->', info)
        },
        // Reuse Vite's processed stylesheet and module links in all languages.
        writeBundle(options) {
          const page = readFileSync(resolve(options.dir || 'dist', 'index.html'), 'utf8')
          for (const code of locales) {
            const dir = resolve(options.dir || 'dist', prefix(code))
            for (const [path, entry] of new Map<string, Battle | undefined>([['', undefined], ...paths])) {
              const { meta, info } = render(code, entry)
              let body = page
                .replace('<html lang="en"', `<html lang="${tag(code)}"`)
                .replace(/<title>[\s\S]*?<\/script>/, () => meta)
                .replace(/<article id="faq">[\s\S]*?<\/article>/, () => info)
              if (entry) body = body.replace('id="atlas"', `id="atlas" data-battle="${entry.id}"`)
              mkdirSync(resolve(dir, path), { recursive: true })
              writeFileSync(resolve(dir, path, 'index.html'), body)
            }
          }
        },
      },
    ],
  }
})
