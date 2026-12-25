import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import { mkdirSync, readFileSync } from 'node:fs'

const root = process.env.TEST_URL || 'http://127.0.0.1:5173/'
const readJson = (path) => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'))
const events = readJson('public/data/battles/index.json')
const names = readJson('public/data/names.json')
const zh = readJson('src/locales/zh.json').dict
const redCliffs = events.find((e) => e.name === 'Battle of Red Cliffs').zh
const events1942 = events.filter((event) => event.year <= 1942 && 1942 <= (event.end ?? event.year)).length
const output = '.cache/test'
mkdirSync(output, { recursive: true })
const args = ['--enable-unsafe-swiftshader']
if (process.env.BROWSER_DNS === 'resolve') {
  const { resolve4 } = await import('node:dns/promises')
  const { hostname } = new URL(root)
  const [addr] = await resolve4(hostname)
  args.push('--host-resolver-rules=MAP ' + hostname + ' ' + addr)
}
const browser = await chromium.launch({
  channel: process.env.CHROME_CHANNEL || 'chrome',
  headless: true,
  args,
})
const errors = []
const revisions = new Set()
function checkDataRequest(request) {
  const path = new URL(request.url()).pathname
  if (!path.endsWith('.bin')) return
  const version = path.match(/\/releases\/([a-f0-9]{16})\/data\//)
  if (!version) errors.push('Unversioned binary request ' + path)
  else revisions.add(version[1])
}
const context = await browser.newContext({
  viewport: { width: 390, height: 844 },
  hasTouch: true,
  isMobile: true,
  deviceScaleFactor: 2,
  reducedMotion: 'reduce',
})
const page = await context.newPage()
page.on('request', checkDataRequest)
page.on('pageerror', (e) => errors.push(String(e)))
page.on('response', (r) => {
  if (r.status() >= 400) errors.push([r.status(), new URL(r.url()).pathname])
})
page.on('console', (m) => {
  if (m.type() === 'error') errors.push(m.text().slice(0, 180))
})
page.setDefaultTimeout(25000)
page.setDefaultNavigationTimeout(45000)
const el = (s) => page.locator(s)
const click = (s) => el(s).click()
const text = (s) => el(s).innerText()
const ready = () => el('#atlas.ready').waitFor({ timeout: 25000 })
const pause = (ms) => page.waitForTimeout(ms)
async function snap(name) {
  await pause(320)
  await page.screenshot({ path: output + '/' + name + '.png', scale: 'css' })
}
async function checkYear(y) {
  await page.waitForFunction(
    (y) =>
      document.querySelector('#track').getAttribute('aria-valuenow') === String(y) &&
      document.querySelector('#atlas').getAttribute('aria-busy') === 'false' &&
      document.querySelector('#progress').hidden,
    y,
  )
  assert.equal(await text('#year strong'), String(Math.abs(y)))
}
const size = () => el('#glow').evaluate((e) => e.offsetWidth)
async function firstLoad() {
  // Delay only the first geometry request so even localhost paints progress.
  // All responses and byte counts still come from the real application.
  const gate = Promise.withResolvers()
  await page.route(
    /\/data\/borders\/\d+\.bin(?:\?.*)?$/,
    async (route) => {
      await gate.promise
      await route.continue()
    },
    { times: 1 },
  )
  try {
    await page.goto(root, { waitUntil: 'domcontentloaded' })
    await page.waitForFunction(() => {
      const bar = document.querySelector('#download')
      return bar && bar.value > 0 && bar.value < bar.max
    })
    await el('#percent').waitFor({ state: 'visible' })
    await el('#download').waitFor({ state: 'visible' })
    const [label, value] = await page.evaluate(() => [
      document.querySelector('#percent').textContent,
      document.querySelector('#download').value,
    ])
    assert.ok(value > 0 && value < 100, 'visible intermediate loading percentage')
    assert.equal(label, value + '%')
    await snap('loading')
  } finally {
    gate.resolve()
  }
}

async function checkLocalizedRoots() {
  await page.setViewportSize({ width: 320, height: 568 })
  for (const code of ['ja', 'ko', 'fr', 'de', 'es', 'pt', 'it', 'ru', 'id']) {
    const { info, dict } = readJson('src/locales/' + code + '.json')
    await page.goto(root + code + '/', { waitUntil: 'domcontentloaded' })
    await ready()
    await checkYear(1942)
    assert.equal(await el('html').getAttribute('lang'), code)
    assert.equal(await el('#language').getAttribute('aria-label'), dict.language)
    assert.equal(await text('#faq h1'), info.heading)
    const questions = el('#faq > details > summary')
    assert.deepEqual(
      await questions.allTextContents(),
      info.items.map(([question]) => question),
    )
    await questions.first().click()
    await el('#faq > details[open] > p').waitFor({ state: 'visible' })
    await page.evaluate(() => document.fonts.ready.then(() => undefined))
    const result = await page.evaluate(() => {
      const faq = document.querySelector('#faq')
      return {
        overflow: document.documentElement.scrollWidth > innerWidth || faq.scrollWidth > faq.clientWidth + 1,
        unfilled: /\{\w+\}/.test(faq.textContent),
      }
    })
    assert.deepEqual(result, { overflow: false, unfilled: false }, code + ' FAQ at 320px')
  }
}

async function checkDefaultSpeed() {
  assert.equal(await el('#speed').inputValue(), '1')
  assert.deepEqual(await el('#speed option').allTextContents(), ['1×', '2×', '5×', '10×', '20×'])
  // Freeze only the last mobile page. Desktop tests still exercise live timers.
  const start = Date.UTC(2025, 0, 1)
  await page.clock.install({ time: new Date(start) })
  await page.clock.pauseAt(new Date(start + 2000))
  try {
    // With time frozen in 1942, the 1944 pack should already download.
    const packs = []
    const record = (req) => {
      if (/\/borders\/\d+\.bin$/.test(req.url())) packs.push(req.url())
    }
    page.on('request', record)
    const nextPack = page.waitForResponse(/\/borders\/58\.bin$/)
    await el('#play').evaluate((button) => button.click())
    assert.equal(await (await nextPack).finished(), null)
    for (const [ms, expected] of [
      [350, 1942],
      [350, 1943],
      [700, 1944],
    ]) {
      await page.clock.fastForward(ms)
      assert.equal(await el('#track').getAttribute('aria-valuenow'), String(expected))
    }
    await el('#play').evaluate((button) => button.click())
    page.off('request', record)
    assert.equal(packs.filter((url) => url.endsWith('/58.bin')).length, 1)
    const track = el('#track')
    const position = () => track.evaluate((bar) => parseFloat(bar.style.getPropertyValue('--pos')))
    assert.ok(Math.abs((await position()) - (81.25 + 6.25 * 14 / 30)) < 0.001)
    await track.evaluate((bar) => bar.dispatchEvent(new KeyboardEvent('keydown', { key: 'Home' })))
    await page.waitForFunction(() => document.querySelector('#atlas').getAttribute('aria-busy') === 'false', null, { polling: 20 })
    await el('#play').evaluate((button) => button.click())
    await page.clock.fastForward(1400)
    assert.equal(await track.getAttribute('aria-valuenow'), '-3240')
    assert.ok(Math.abs((await position()) - (6.25 * 2) / 30) < 0.001)
    await page.clock.fastForward(19600)
    assert.equal(await track.getAttribute('aria-valuenow'), '-1000')
    assert.equal(await position(), 6.25)
    await el('#play').evaluate((button) => button.click())
  } finally {
    await page.clock.resume()
  }
}

try {
  await firstLoad()
  await ready()
  assert.equal(await el('html').getAttribute('lang'), 'en')
  await checkYear(1942)
  assert.equal(await text('#count'), String(events1942))
  await snap('phone')
  const before = await size()
  const cdp = await context.newCDPSession(page)
  const touch = (type, points) =>
    cdp.send('Input.dispatchTouchEvent', { type, touchPoints: points.map(([x, y], id) => ({ x, y, id })) })
  await touch('touchStart', [
    [136, 370],
    [254, 370],
  ])
  await touch('touchMove', [
    [110, 370],
    [280, 370],
  ])
  await touch('touchMove', [
    [95, 370],
    [295, 370],
  ])
  await touch('touchEnd', [])
  await pause(250)
  assert.ok((await size()) > before * 1.45, 'pinch must zoom in')
  await click('#reset')
  await pause(180)
  const center = await el('#coordinates').textContent()
  await touch('touchStart', [[194, 360]])
  await touch('touchMove', [[232, 372]])
  await touch('touchEnd', [])
  await pause(180)
  assert.notEqual(await el('#coordinates').textContent(), center)
  await click('#reset')
  await click('#mobile-events')
  await click('[data-result="0"]')
  await snap('detail')
  assert.match(await text('#panel h2'), /Stalingrad/)
  assert.match(await text('#panel'), /1943/)
  await click('#dismiss-panel')
  await click('#search')
  await el('#query').fill('Waterloo')
  await el('#query').press('Enter')
  await checkYear(1815)
  await snap('waterloo')
  assert.match(await text('#panel h2'), /Waterloo/)
  await click('#dismiss-panel')
  await click('#year')
  await el('#typed').fill('1')
  await el('#bc').selectOption('-1')
  await click('.gold')
  await checkYear(-1)
  await click('#next')
  await checkYear(1)
  await click('#prev')
  await checkYear(-1)
  await click('#year')
  await el('#astro').check()
  assert.equal(await el('#typed').inputValue(), '0')
  await click('.gold')
  await checkYear(0)
  assert.ok(page.url().includes('calendar=astro'))
  await page.reload()
  await ready()
  await checkYear(0)
  await click('#prev')
  assert.equal(await text('#year strong'), '-1')
  await click('#next')
  await checkYear(0)
  await click('#next')
  await checkYear(1)
  await click('#prev')
  await checkYear(0)
  await click('#year')
  await el('#astro').uncheck()
  assert.equal(await el('#typed').inputValue(), '1')
  assert.equal(await el('#bc').inputValue(), '-1')
  await click('.gold')
  await checkYear(-1)
  await click('#layers')
  for (const key of ['political', 'grid', 'battles', 'milestones', 'births', 'disputes', 'labels']) {
    const selector = '[data-layer="' + key + '"]'
    await click(selector)
    assert.equal(await el(selector).getAttribute('aria-checked'), 'false')
    await click(selector)
  }
  await click('#layers')
  await click('#language')
  await click('#menu a[lang=zh-Hans]')
  await ready()
  await checkYear(-1)
  assert.equal(await el('html').getAttribute('lang'), 'zh-Hans')
  await click('#search')
  await el('#query').fill(redCliffs)
  await el('#query').press('Enter')
  await checkYear(208)
  await snap('zh')
  assert.equal(await text('#panel h2'), redCliffs)
  await click('#dismiss-panel')
  await click('#reset')
  for (const [width, height] of [
    [320, 568],
    [375, 667],
    [430, 932],
    [844, 390],
    [768, 1024],
    [1024, 768],
  ]) {
    await page.setViewportSize({ width, height })
    await pause(130)
    const widthOK = await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)
    assert.ok(widthOK, 'overflow at ' + width)
    await snap('zh-' + width)
  }
  console.log('Touch gestures, date entry, layers, localization and viewport checks passed.')
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto(root + 'zh/?year=2024&polity=-67')
  await ready()
  await el('#dismiss-panel').waitFor()
  const dispute = readJson('scripts/claim-labels.json').zh
  assert.equal(await text('#panel h2'), dispute['_dispute:Western Sahara'])
  assert.ok((await text('#panel')).includes(zh.parties))
  await snap('sahara-phone')
  await click('#dismiss-panel')
  await snap('sahara-phone-map')
  await checkLocalizedRoots()
  await checkDefaultSpeed()
  console.log('First-load progress, 1× playback, nine translated roots and narrow-screen FAQs passed.')
  const pc = await browser.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' })
  pc.on('request', checkDataRequest)
  pc.on('pageerror', (e) => errors.push(String(e)))
  await pc.goto(root)
  await pc.waitForSelector('#atlas.ready', { timeout: 25000 })
  const clickPc = (s) => pc.locator(s).click()
  const coordinate = () => pc.locator('#coordinates').textContent()
  const pos = await coordinate()
  await pc.mouse.move(750, 427)
  await pc.mouse.down()
  await pc.mouse.move(615, 480, { steps: 5 })
  await pc.mouse.up()
  await pause(180)
  assert.notEqual(pos, await coordinate())
  await clickPc('#reset')
  await pause(180)
  assert.equal(pos, await coordinate())
  const radius = () => pc.locator('#glow').evaluate((e) => e.offsetWidth)
  const old = await radius()
  await pc.mouse.move(700, 425)
  await pc.keyboard.down('Control')
  await pc.mouse.wheel(0, -56)
  await pc.keyboard.up('Control')
  await pause(240)
  assert.ok((await radius()) > old * 1.25, 'trackpad-style pinch must zoom in')
  await clickPc('#reset')
  await pc.locator('#scale').selectOption('100')
  const slider = await pc.locator('#track').boundingBox()
  await pc.mouse.move(slider.x + 1, slider.y + 12)
  await pc.mouse.down()
  await pc.mouse.move(slider.x + 0.5 * slider.width, slider.y + 12, { steps: 6 })
  await pc.mouse.up()
  await pause(400)
  const y = Number(await pc.locator('#track').getAttribute('aria-valuenow'))
  assert.equal(y, 1942)
  await pc.locator('#speed').selectOption('5')
  await clickPc('#play')
  await pc.waitForFunction(
    () => Number(document.querySelector('#track').getAttribute('aria-valuenow')) >= 1944,
  )
  await clickPc('#play')
  await pc.waitForSelector('#atlas[aria-busy=false]')
  await clickPc('#countries')
  await pc.locator('#query').fill('Japan')
  await clickPc('[data-result="0"]')
  await pc.waitForSelector('#panel:not([hidden])')
  assert.match(await pc.locator('#panel h2').innerText(), /Japan/)
  await clickPc('#dismiss-panel')
  await clickPc('#search')
  await pc.locator('#query').fill('1279')
  await pc.locator('#query').press('Enter')
  await pc.waitForSelector('#atlas[aria-busy=false]')
  await clickPc('#reset')
  await pause(250)
  await pc.screenshot({ path: output + '/yuan.png' })
  assert.equal(await pc.locator('#year strong').innerText(), '1279')
  await pc.waitForSelector('#atlas[aria-busy=false]')
  await clickPc('#countries')
  await pc.locator('#query').fill('Yuan Dynasty')
  await clickPc('[data-result="0"]')
  await pc.waitForSelector('#panel:not([hidden])')
  assert.match(await pc.locator('#panel h2').innerText(), /Yuan/)
  await clickPc('#dismiss-panel')
  await clickPc('#hints a')
  await clickPc('#faq > details:first-of-type summary')
  assert.equal(await pc.locator('#faq details[open]').count(), 1)
  for (const path of ['robots.txt', 'sitemap.xml']) {
    const response = await pc.goto(root + path)
    assert.equal(response.status(), 200)
    assert.match(await response.text(), /countryhistory.org/)
  }
  await pc.goto(root + 'battles/battle-of-waterloo/')
  await pc.waitForSelector('#atlas.ready #dismiss-panel', { timeout: 25000 })
  assert.match(await pc.locator('#panel h2').innerText(), /Waterloo/)
  assert.match(await pc.title(), /1815/)
  await clickPc('#dismiss-panel')
  await clickPc('#search')
  await pc.locator('#query').fill('Louisiana Purchase')
  await pc.locator('#query').press('Enter')
  await pc.waitForSelector('#panel h2')
  await pause(320)
  assert.match(await pc.locator('#panel').innerText(), /Territorial claim/i)
  await pc.screenshot({ path: output + '/claim.png' })
  for (const [query, name, wanted] of [
    ['year=-225&battle=Q15941779', 'wei', new RegExp(names.Wei + '.*' + names.Qin, 's')],
    [
      'year=-331&battle=H31b03f99d028',
      'babylon',
      new RegExp(events.find((e) => e.id === 'H31b03f99d028').zh),
    ],
    ['year=1946&battle=Q19854412', 'changchun', new RegExp(zh.northeast.slice(0, 7))],
    ['year=1946&polity=10911', 'northeast', new RegExp(zh.northeast.slice(0, 7))],
  ]) {
    await pc.goto(root + 'zh/?' + query)
    await pc.waitForSelector('#atlas.ready #dismiss-panel')
    if (name === 'wei') await pc.waitForSelector('#related button')
    assert.match(await pc.locator('#panel').innerText(), wanted)
    await pause(360)
    await pc.screenshot({ path: output + '/' + name + '.png' })
  }
  await clickPc('#regional')
  assert.ok((await pc.locator('#results button').count()) > 0)
  await clickPc('#dismiss')
  await clickPc('#search')
  await pc.locator('#query').fill('1856')
  await pc.locator('#query').press('Enter')
  await pc.waitForSelector('#atlas[aria-busy=false]')
  await clickPc('#countries')
  await pc.locator('#query').fill('United States of America')
  await clickPc('[data-result="0"]')
  await pc.waitForSelector('#panel:not([hidden])')
  await pause(360)
  await pc.screenshot({ path: output + '/us.png' })
  await pc.goto(root + 'zh/?year=1045')
  await pc.waitForSelector('#atlas.ready #year')
  await pc.evaluate(() => document.fonts.ready)
  for (const [width, height] of [
    [1440, 900],
    [1024, 680],
    [820, 600],
  ]) {
    await pc.setViewportSize({ width, height })
    const heights = new Set()
    let baseline
    for (const value of [1045, 1942, 7, -3300, 1045]) {
      await clickPc('#year')
      await pc.locator('#typed').fill(String(Math.abs(value)))
      await pc.locator('#bc').selectOption(value < 0 ? '-1' : '1')
      await clickPc('.gold')
      await pc.waitForSelector('#atlas[aria-busy=false]')
      assert.equal(await pc.locator('#year strong').innerText(), String(Math.abs(value)))
      const { top, bottom, timeline } = await pc.evaluate(() => {
        const rect = (s) => document.querySelector(s).getBoundingClientRect()
        return {
          top: ['#summary', '#year strong', '#suffix'].map((s) => rect(s).top),
          bottom: rect('#summary').bottom,
          timeline: rect('#timeline').top,
        }
      })
      baseline ??= top
      assert.deepEqual(top, baseline, 'Desktop dates must stay anchored across event counts')
      assert.ok(bottom < timeline, 'Events must clear the timeline')
      heights.add(bottom)
    }
    assert.ok(heights.size >= 2, 'The event section should still shrink in sparse years')
    await pc.screenshot({ path: output + '/anchor-' + width + '.png' })
  }
  await pc.setViewportSize({ width: 1440, height: 900 })
  for (const [date, id, lang, focusYear] of [
    [-241, 'Q1134649', 'zh', -241],
    [-52, 'Q131386', 'fr', -52],
    [636, 'Q836844', 'ja', 637],
    [711, 'Q504172', 'es', 711],
  ]) {
    await pc.goto(root + lang + '/?year=' + date + '&battle=' + id)
    await pc.waitForSelector('#atlas.ready #related button')
    const title = readJson('public/data/labels/' + lang + '.json')[id]
    assert.equal(await pc.locator('#panel h2').textContent(), title)
    assert.equal(await pc.locator('#related button').count(), 2)
    await pause(400)
    await pc.screenshot({ path: output + '/transition-' + id + '.png' })
    await clickPc('#related button[data-date="' + focusYear + '"]')
    await pc.waitForSelector('#atlas[aria-busy=false]')
    assert.equal(await pc.locator('#year strong').innerText(), String(Math.abs(focusYear)))
    if (id === 'Q1134649') {
      await clickPc('#countries')
      await pc.locator('#query').fill('Roman Republic')
      await clickPc('[data-result="0"]')
      await clickPc('#changes')
      await pc.locator('#query').fill(title)
      await clickPc('[data-result="0"]')
      assert.equal(await pc.locator('#panel h2').textContent(), title)
    }
  }
  const polities = readJson('public/data/borders/index.json')
  for (const [year, name, file] of [
    [1925, 'Fengtian clique (Zhang Zuolin)', 'warlords'],
    [1750, 'Kingdom of Kongo', 'kongo'],
    [1200, 'Cahokia', 'cahokia'],
    [700, 'Tikal', 'tikal'],
    [700, 'Wari Empire', 'wari'],
  ]) {
    const id = polities.find((p) => p.name === name && p.from <= year && year <= p.to).id
    await pc.goto(root + 'zh/?year=' + year + '&polity=' + id)
    await pc.waitForSelector('#atlas.ready #dismiss-panel')
    assert.equal(await pc.locator('#panel h2').innerText(), names[name])
    assert.ok((await pc.locator('#panel').innerText()).includes(year === 1925 ? zh.warlordNote : zh.coreNote))
    await pause(350)
    await pc.screenshot({ path: output + '/' + file + '.png' })
  }
  await pc.addInitScript(() => {
    const ctx = CanvasRenderingContext2D.prototype
    const fill = ctx.fillText,
      clear = ctx.clearRect
    ctx.clearRect = function (...args) {
      if (this.canvas.id === 'map') window.mapLabels = []
      return clear.apply(this, args)
    }
    ctx.fillText = function (...args) {
      if (this.canvas.id === 'map') window.mapLabels.push(args[0])
      return fill.apply(this, args)
    }
  })
  const claims = readJson('public/data/claims.json')
  const borders = readJson('public/data/borders/index.json')
  for (const [year, territory, zoomSteps, file] of [
    [1795, 'Spanish Louisiana', 4, 'louisiana'],
    [1550, 'Caddo confederacies', -2, 'americas'],
    [2024, 'Canada', 6, 'border'],
    [2024, 'Western Sahara', 0, 'sahara'],
    [2024, 'Aksai Chin', 0, 'aksai'],
    [570, 'Quraysh of Mecca', 3, 'arabia'],
  ]) {
    const place = [...borders, ...claims].find((e) => e.name === territory && e.from <= year && e.to >= year)
    await pc.goto(root + '?year=' + year + '&polity=' + place.id)
    await pc.waitForSelector('#atlas.ready #dismiss-panel')
    if (place.parties) {
      for (const name of place.parties) assert.ok((await pc.locator('#panel').innerText()).includes(name))
      await pause(300)
      await pc.screenshot({ path: output + '/' + file + '-panel.png' })
    }
    await clickPc('#dismiss-panel')
    for (let j = 0; j < Math.abs(zoomSteps); j++) await pc.locator('#map').press(zoomSteps > 0 ? '+' : '-')
    await pause(480)
    const labels = await pc.evaluate(() => window.mapLabels)
    console.log('Map labels', file, labels.slice(0, 15))
    await pc.screenshot({ path: output + '/' + file + '.png' })
    assert.ok(labels.length > 0, file)
    if (file === 'americas')
      assert.ok(
        labels.includes('Spanish Empire') &&
          labels.includes('Haudenosaunee') &&
          labels.includes('Caddo confederacies'),
      )
    if (file === 'border') assert.ok(labels.includes('Canada') && labels.includes('United States of America'))
    if (file === 'louisiana') assert.ok(!labels.includes('French First Republic'))
    if (file === 'sahara') assert.ok(labels.includes('Western Sahara'))
    if (file === 'louisiana')
      assert.ok(labels.includes('Spanish Louisiana') && labels.includes('Northern New Spain'))
  }
  for (const [id, pattern, file] of [
    ['He0cc4f6effdc', /Muhammad/, 'mecca'],
    ['H66c0071fbc61', /Birth of Albert Einstein/, 'einstein'],
  ]) {
    await pc.goto(root + '?event=' + id)
    await pc.waitForSelector('#atlas.ready #dismiss-panel')
    assert.match(await pc.locator('#panel h2').innerText(), pattern)
    await pause(400)
    await pc.screenshot({ path: output + '/' + file + '.png' })
  }
  await pc.goto(root + '?event=H8858dba16a56')
  await pc.waitForSelector('#atlas.ready #dismiss-panel')
  assert.match(await pc.locator('#panel h2').innerText(), /Birth of Jesus/)
  assert.match(await pc.locator('#panel').innerText(), /6 BC.*4 BC/)
  assert.equal(await pc.locator('#picks .milestone').count(), 1)
  await pause(350)
  await pc.screenshot({ path: output + '/bethlehem.png' })
  await pc.goto(root + 'zh/battles/trojan-war/')
  await pc.waitForSelector('#atlas.ready #dismiss-panel')
  assert.ok((await pc.locator('#panel').innerText()).includes(zh.legend))
  assert.ok((await pc.title()).includes(zh.traditional))
  assert.equal(await pc.locator('#year strong').innerText(), '1194')
  await pause(360)
  await pc.screenshot({ path: output + '/troy.png' })
  await clickPc('#dismiss-panel')
  await clickPc('#search')
  await pc.locator('#query').fill('Ancient Greece')
  assert.ok((await pc.locator('#results button').count()) > 20)
  await clickPc('#dismiss')
  assert.deepEqual(errors, [])
  assert.equal(revisions.size, 1)
  console.log(
    'Desktop navigation, trackpad-style input, timeline, autoplay, search, FAQ and SEO checks passed.',
  )
} catch (e) {
  console.log(errors)
  await snap('failure')
  throw e
} finally {
  await browser.close()
}
