import '@fontsource/cinzel/latin-500.css'
import '@fontsource/cormorant-garamond/latin-500.css'
import '@fontsource-variable/source-sans-3/index.css'
import './style.css'
import changes from './changes.json'
import topics from './locales/search.json'
import { geoContains } from 'd3-geo'
import { gunzipSync, strFromU8 } from 'fflate'
import { loadBorderIndex, loadBorders, prefetchNextBorders } from '../scripts/borders-loader'
import {
  active,
  serial,
  calendar,
  stepYear,
  byRank,
  byArea,
  first,
  last,
  clamp,
  coord,
  type Border,
  type BorderEntry,
  type Battle,
} from './model'
import {
  t,
  zh,
  lang,
  label,
  setNames,
  names,
  era,
  eventName,
  warName,
  range,
  yearText,
  parseDate,
  astronomical,
  setAstronomical,
  displayYear,
} from './i18n'
import { btn, layout } from './layout'
import { icon as i } from './icons'
import { isClaim, isDispute, type Claim } from './claim'
import { dateLabel, languages, prefix, tag, locales } from './languages'
import { timeline } from './timeline'
import { download } from './download'
import { createGlobe } from './globe'

const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T
const esc = (s: string) =>
  s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;')
const root = import.meta.env.BASE_URL
const atlas = $('atlas')
atlas.innerHTML = layout
const progress = $('progress'),
  dialog = $<HTMLDialogElement>('popup'),
  panel = $('panel'),
  menu = $('menu')
const tip = $('tooltip')
const params = new URLSearchParams(location.search)
const inputYear = params.get('year')
const parsed = astronomical && inputYear?.trim() ? calendar(Number(inputYear)) : Number(inputYear)
let year = Number.isInteger(parsed) && parsed >= first && parsed <= last && parsed !== 0 ? parsed : 1942
let index: BorderEntry[] = [],
  borders: Border[] = [],
  battles: Battle[] = [],
  events: Battle[] = []
let highlights: Record<string, { summary: string; url: string }> = {}
let claims: Claim[] = []
const visibleClaims = () => claims.filter((c) => active(c, year))
let globe: Awaited<ReturnType<typeof createGlobe>>
let selected: Battle | Border | null = null
let ticket = 0
const track = timeline(
  atlas,
  year,
  (y) => void setYear(y),
  (y) => void prefetchNextBorders(y, download),
)
const nameOf = (e: Battle | BorderEntry) => ('year' in e ? eventName(e) : label(e))
const participant = (key: string) => names['_dispute:' + key] || key
const eventIcon = (e: Battle) =>
  e.kind === 'birth'
    ? 'UserRound'
    : e.kind === 'milestone'
      ? 'Star'
      : e.kind === 'legend'
        ? 'BookOpen'
        : e.kind === 'transfer'
          ? 'Flag'
          : 'Swords'
const yearsOf = (e: Battle | BorderEntry) => ('year' in e ? range(e.year, e.end) : range(e.from, e.to))
const valid = (n: number) => n !== 0 && n >= first && n <= last
const getJson = async (path: string) => {
  const bytes = await download('data/' + path)
  return JSON.parse(strFromU8(path.endsWith('.bin') ? gunzipSync(bytes) : bytes))
}
function showError(err: unknown) {
  console.error(err)
  track.pause()
  progress.hidden = false
  progress.innerHTML = t.failure + ' <button>' + t.retry + '</button>'
  progress.querySelector('button')!.onclick = () => location.reload()
}
let urlTimer = 0
function syncUrl() {
  clearTimeout(urlTimer)
  urlTimer = 0
  const url = new URL(location.href)
  if (
    location.pathname.includes('/battles/') &&
    atlas.dataset.battle &&
    selected?.id === atlas.dataset.battle &&
    !params.has('year') &&
    'year' in selected &&
    selected.year === year
  )
    return
  url.pathname = root + prefix(lang)
  url.searchParams.set('year', String(displayYear(year)))
  if (astronomical) url.searchParams.set('calendar', 'astro')
  else url.searchParams.delete('calendar')
  url.searchParams.delete('battle')
  url.searchParams.delete('event')
  url.searchParams.delete('polity')
  if (selected)
    url.searchParams.set(
      'year' in selected
        ? selected.kind === 'milestone' || selected.kind === 'birth'
          ? 'event'
          : 'battle'
        : 'polity',
      String(selected.id),
    )
  history.replaceState(null, '', url)
}
function updateSummary() {
  $('era').textContent = era(year)
  $('suffix').textContent = astronomical ? '' : year < 0 ? t.bce : t.ce
  $('year').querySelector('strong')!.textContent = String(astronomical ? serial(year) : Math.abs(year))
  $('year').setAttribute('aria-label', t.year + ' · ' + yearText(year))
  $('total').textContent = String(borders.length + visibleClaims().length)
  $('count').textContent = String(events.length)
  $('picks').innerHTML =
    events
      .slice(0, 3)
      .map(
        (e, j) =>
          `<button data-pick="${j}"><span class="pin ${e.kind || 'battle'}">${i(eventIcon(e), 15)}</span><span>${esc(eventName(e))}</span>${i('ChevronRight', 15)}</button>`,
      )
      .join('') || '<p>' + t.noBattles + '</p>'
  $('view-all').hidden = !events.length
}
function hover(item: Battle | Border | null, x: number, y: number) {
  tip.hidden = !item
  if (!item) return
  tip.innerHTML = '<strong>' + esc(nameOf(item)) + '</strong><small>' + yearsOf(item) + '</small>'
  tip.style.left = clamp(x + 15, 5, atlas.clientWidth - tip.offsetWidth - 8) + 'px'
  tip.style.top = (y > tip.offsetHeight + 24 ? y - tip.offsetHeight - 12 : y + 18) + 'px'
}
function closeDetails() {
  selected = null
  panel.hidden = true
  atlas.classList.remove('details-open')
  globe?.select(null)
}
async function setYear(target: number, initial = false) {
  const own = ++ticket
  closeDetails()
  hover(null, 0, 0)
  year = target
  track.show(year)
  const rows = index.filter((entry) => active(entry, year))
  const unchanged = borders.length === rows.length && borders.every((b) => active(b, year))
  // Rapid playback can exceed browser limits on history.replaceState.
  if (!initial) {
    if (!track.isPlaying()) syncUrl()
    else if (!urlTimer) urlTimer = window.setTimeout(syncUrl, 400)
  }
  $('year').querySelector('strong')!.textContent = String(astronomical ? serial(year) : Math.abs(year))
  $('suffix').textContent = astronomical ? '' : year < 0 ? t.bce : t.ce
  const disabled = ['map', 'battles', 'countries', 'key', 'mobile-events']
  let timeout = 0
  try {
    if (!unchanged) {
      atlas.setAttribute('aria-busy', 'true')
      for (const id of disabled) $(id).inert = true
      $('total').textContent = '…'
      $('count').textContent = '…'
      $('era').textContent = era(year)
      if (!initial) progress.textContent = t.loading
      timeout = window.setTimeout(() => {
        if (own !== ticket) return
        progress.hidden = false
        atlas.classList.add('waiting')
      }, 120)
      const result = await loadBorders(year, download)
      if (ticket !== own) return
      borders = result.sort(byArea)
    }
    events = battles.filter((b) => b.year <= year && year <= (b.end ?? b.year))
    updateSummary()
    globe.show(borders, events, visibleClaims())
    progress.hidden = true
    return true
  } catch (err) {
    if (ticket === own) showError(err)
  } finally {
    clearTimeout(timeout)
    if (own === ticket) {
      atlas.setAttribute('aria-busy', 'false')
      atlas.classList.remove('waiting')
      for (const id of disabled) $(id).inert = false
    }
  }
}
function openDialog(html: string) {
  track.pause()
  closeMenu()
  dialog.innerHTML = html
  dialog.showModal()
  $('dismiss').onclick = () => dialog.close()
  dialog.querySelector('input')?.focus()
}
function jump() {
  openDialog(`<form class="year-form"><h2>${t.year}${btn('dismiss', 'X', t.close)}</h2>
    <div><input type="number" id="typed" min="1" max="3400" value="${Math.abs(year)}" aria-label="${t.hour}" inputmode="numeric" required>
    <select id="bc" aria-label="${t.time}"><option value="1">${t.ce}</option><option value="-1" ${year < 0 ? 'selected' : ''}>${t.bce}</option></select>
    <button class="gold">${t.go}</button></div><p id="error" role="alert"></p>
    <label class="calendar-mode"><input type="checkbox" id="astro" ${astronomical ? 'checked' : ''}> ${t.astronomy}</label>
    <p>${t.calendarNote}</p></form>`)
  $<HTMLButtonElement>('dismiss').type = 'button'
  const typed = $<HTMLInputElement>('typed')
  const bc = $<HTMLSelectElement>('bc')
  const astro = $<HTMLInputElement>('astro')
  function refresh(value: number) {
    const mode = astro.checked
    typed.min = mode ? String(serial(first)) : '1'
    typed.max = mode ? String(last) : String(-first)
    typed.inputMode = mode ? 'text' : 'numeric'
    typed.value = String(mode ? serial(value) : Math.abs(value))
    bc.hidden = mode
    bc.value = value < 0 ? '-1' : '1'
    $('error').textContent = mode ? serial(first) + ' — ' + last : rangeLabel()
  }
  const rangeLabel = () => dateLabel(lang, first, t.bce) + ' — ' + dateLabel(lang, last, t.bce)
  refresh(year)
  astro.onchange = () => {
    const n = typed.valueAsNumber
    const entered = astro.checked ? n * Number(bc.value) : calendar(n)
    refresh(valid(entered) ? entered : year)
  }
  typed.select()
  dialog.querySelector('form')!.onsubmit = (e) => {
    e.preventDefault()
    const n = astro.checked ? calendar(typed.valueAsNumber) : typed.valueAsNumber * Number(bc.value)
    if (!Number.isInteger(n) || !valid(n)) {
      $('error').textContent = t.yearError
      return
    }
    dialog.close()
    setAstronomical(astro.checked)
    track.drawTicks()
    searchFields.clear()
    void setYear(n)
  }
}
const normalize = (s: string) =>
  s
    .normalize('NFKD')
    .toLowerCase()
    .replace(/[\u0300-\u036f]/g, '')
    .trim()
declare const __REGIONAL_ALIASES__: Record<string, string>
const regionalAliases = __REGIONAL_ALIASES__
const searchFields = new Map<Battle | BorderEntry, string>()
function topic(e: Battle) {
  const key = e.collection ?? ''
  if (key.startsWith('warlords_')) return topics.warlords
  if (e.kind === 'birth') return t.birth + ' ' + ((topics as Record<string, string>)[key] || '')
  if (e.kind === 'milestone') {
    const prophet = key === 'milestones_prophet' || e.id === 'H07bf53128602'
    return [
      topics.milestones,
      t.milestone,
      prophet ? topics.prophet : '',
      prophet || key === 'milestones_islam' ? topics.islam : '',
    ].join(' ')
  }
  if (key.startsWith('rome_') || /Punic War|Gallic War|Roman conquest|Dacian War/.test(e.war)) {
    const period = /Punic War/.test(e.war) ? 'rome_punic' : e.war === 'Gallic War' ? 'rome_gaul' : key
    return topics.rome + ' ' + ((topics as Record<string, string>)[period] || '')
  }
  if (
    key === 'islam_expansion' ||
    (e.year >= 622 && e.year <= 750 && /Muslim|Islam|Umayyad|Arab|Fitna|Ridda|Abbasid/.test(e.war))
  )
    return topics.islam_expansion
  if (key.startsWith('europe_')) return topics.europe
  if (
    key.startsWith('greece_') ||
    e.war === 'Wars of Alexander the Great' ||
    (e.year < 330 && e.lon >= 19 && e.lon <= 28.6 && e.lat >= 34.7 && e.lat <= 41.5)
  ) {
    return [
      topics.greece,
      e.year < 330 ? topics.ancientGreece : '',
      e.id === 'Q42937' ? topics.troy : '',
      e.war === 'Wars of Alexander the Great' ? topics.alexander : '',
    ].join(' ')
  }
  if (key.startsWith('china_')) {
    const period =
      e.year >= -770 && e.year <= -476
        ? topics.china_spring
        : e.year >= -475 && e.year <= -221
          ? topics.china_warring
          : e.year >= 184 && e.year <= 280
            ? topics.china_threekingdoms
            : ''
    return topics.china + ' ' + ((topics as Record<string, string>)[key] || period)
  }
  return (topics as Record<string, string>)[key] || ''
}
function matches(e: Battle | BorderEntry, q: string) {
  if (!q) return true
  if (!searchFields.has(e)) {
    const extras =
      'year' in e
        ? [
            eventName(e),
            topic(e),
            warName(e),
            e.war,
            e.warZh,
            e.zh,
            e.wikiZh,
            e.wiki,
            e.id,
            displayYear(e.year),
          ]
        : [
            ...(isDispute(e) ? [...e.parties, ...e.parties.map(participant), t.disputed] : []),
            names[e.name],
            regionalAliases[e.name],
            e.wiki,
            e.qid,
            label(e, true),
            e.memberOf,
            e.region === 'warlord' ? topics.warlords : '',
          ]
    searchFields.set(e, normalize([e.name, ...extras].join(' ')))
  }
  return searchFields.get(e)!.includes(q)
}
function list(kind: 'search' | 'countries' | 'battles', subset = events, place = '', chronology = false) {
  const title =
    kind === 'search'
      ? t.suggest
      : chronology
        ? place + t.changes
        : place + yearText(year) + ' · ' + (kind === 'countries' ? t.countries : t.battles)
  const placeholder = kind === 'search' ? t.search : t.filter
  openDialog(`<div class="input">${i('Search', 20)}<input id="query" autocomplete="off" aria-label="${placeholder}" placeholder="${placeholder}">${btn('dismiss', 'X', t.close)}</div>
    <h3 id="result-title"></h3><div id="results"></div>`)
  const input = $<HTMLInputElement>('query')
  const results = $('results')
  let data: (BorderEntry | Battle | number)[] = [],
    limit = 0
  function render() {
    const previous = limit
    limit += 55
    $('more')?.remove()
    if (!data.length)
      results.innerHTML = '<p>' + (kind === 'battles' && !subset.length ? t.noBattles : t.noResults) + '</p>'
    results.insertAdjacentHTML(
      'beforeend',
      data
        .slice(previous, limit)
        .map((e, j) => {
          const year = typeof e === 'number',
            event = !year && 'year' in e
          const title = year ? t.year : nameOf(e)
          const sub = year
            ? ''
            : event
              ? warName(e) || t[e.kind || 'battle']
              : isDispute(e)
                ? t.disputed
                : e.id < 0
                  ? t.claim
                  : e.region
                    ? t[e.region]
                    : t.flag
          const time = year ? yearText(e) : yearsOf(e)
          return `<button data-result="${previous + j}">${i(year ? 'CalendarDays' : event ? eventIcon(e) : 'Flag')}<span>${esc(title)}<small>${esc(sub)}</small></span><time>${time}</time>${i('ChevronRight', 15)}</button>`
        })
        .join(''),
    )
    if (data.length > limit)
      results.insertAdjacentHTML('beforeend', '<button id="more">' + t.more + ' +</button>')
  }
  function find() {
    const q = normalize(input.value)
    const date = parseDate(q)
    if (kind === 'search') {
      if (!q) {
        data = [
          ...events.slice(0, 3),
          ...borders.slice(0, 4),
          ...battles.filter((e) => e.id in highlights && !events.includes(e)),
        ]
      } else {
        const groups = new Map<string, BorderEntry>()
        const distance = (b: BorderEntry) => Math.max(0, b.from - year, year - b.to)
        for (const row of [...claims, ...index]) {
          if (!matches(row, q)) continue
          const prev = groups.get(row.name)
          if (!prev || distance(prev) > distance(row)) groups.set(row.name, row)
        }
        const list = [...groups.values(), ...battles.filter((e) => matches(e, q))]
        const score = (e: Battle | BorderEntry) => {
          const name = normalize(nameOf(e))
          return (
            (name === q ? 10000 : name.startsWith(q) ? 3000 : name.includes(q) ? 2000 : 0) +
            ('year' in e ? e.rank : distance(e) === 0 ? 300 : 10)
          )
        }
        data = list.sort((a, b) => score(b) - score(a))
        if (valid(date)) data.unshift(date)
      }
    } else
      data = (kind === 'countries' ? [...visibleClaims(), ...borders] : subset).filter((e) => matches(e, q))
    $('result-title').textContent =
      !q && kind === 'search' ? title : (kind === 'search' ? t.suggest : title) + ' (' + data.length + ')'
    limit = 0
    results.innerHTML = ''
    results.scrollTop = 0
    render()
  }
  input.oninput = find
  input.onkeydown = (e) => {
    if (e.key === 'Enter' && !e.isComposing) {
      e.preventDefault()
      results.querySelector('button')?.click()
    }
    if (e.key === 'ArrowDown') results.querySelector('button')?.focus()
  }
  results.onclick = (e) => {
    const button = (e.target as HTMLElement).closest('button')
    if (!button) return
    if (button.id === 'more') {
      render()
      return
    }
    const entry = data[Number(button.dataset.result)]
    dialog.close()
    if (typeof entry === 'number') void setYear(entry)
    else void focus(entry)
  }
  find()
}
function link(url: string, title: string) {
  return `<a target="_blank" rel="noopener noreferrer" href="${esc(url)}">${title}${i('ExternalLink', 14)}</a>`
}
const within = (region: Border, event: Battle) =>
  geoContains({ type: 'MultiPolygon', coordinates: region.coordinates }, [event.lon, event.lat])
async function comparison(event: Battle, node: HTMLElement) {
  const change = changes.find((c) => c.ids.includes(event.id))
  if (change) {
    // A naval battle or field campaign can affect a different site.
    const render = (date: number, name: string) =>
      `<button type="button" data-date="${date}"><time>${yearText(date)}</time> ${esc(names[name] || name)}</button>`
    node.innerHTML =
      `<div>${t.changes} · ${coord(change.lat, 'lat')} · ${coord(change.lon, 'lon')}</div>` +
      render(stepYear(change.year, -1), change.from) +
      ' → ' +
      render(change.year, change.to)
    for (const button of node.querySelectorAll('button'))
      button.onclick = async () => {
        if (await setYear(Number(button.dataset.date))) globe.fly(change, 5)
      }
    return
  }
  // Compare the site's dated map entries without inferring a cause for the change.
  const dates = [stepYear(event.year, -1), event.end ?? event.year]
  const places = await Promise.all(
    dates.map(async (date) => {
      const rows = await loadBorders(date, download)
      return rows.find((row) => within(row, event))
    }),
  )
  if (!node.isConnected || !places[0] || !places[1] || places[0].name === places[1].name) return
  node.innerHTML = places
    .map(
      (p, j) =>
        `<button type="button" data-date="${dates[j]}"><time>${yearText(dates[j]!)}</time> ${esc(label(p!))}</button>`,
    )
    .join(' → ')
  node.querySelectorAll('button').forEach((b) => (b.onclick = () => void setYear(Number(b.dataset.date))))
}
function describe(item: Battle | Border) {
  const event = 'year' in item
  const regional = event ? [] : events.filter((e) => within(item, e))
  const linked = new Set(
    event ? [] : changes.filter((c) => c.from === item.name || c.to === item.name).flatMap((c) => c.ids),
  )
  const northeast =
    year >= 1945 &&
    year <= 1947 &&
    (event
      ? item.lon > 115 &&
        item.lon < 135 &&
        item.lat > 40 &&
        item.lat < 53.6 &&
        borders.some((b) => b.name === 'Republic of China' && within(b, item))
      : item.name === 'Republic of China')
  const korea = !event && ['Korea (US zone)', 'Korea (Soviet zone)'].includes(item.name)
  const highlight = event ? highlights[item.id] : null
  const qid = event ? (/^Q\d+$/.test(item.id) ? item.id : '') : item.qid
  const article =
    event && (zh || !item.wiki) && item.wikiZh
      ? 'https://zh.wikipedia.org/wiki/' + encodeURIComponent(item.wikiZh)
      : item.wiki
        ? 'https://en.wikipedia.org/wiki/' + encodeURIComponent(item.wiki.replaceAll(' ', '_'))
        : ''
  const detail = (key: string, value: string) => `<div><dt>${key}</dt><dd>${esc(value)}</dd></div>`
  const content = event
    ? detail(item.uncertain ? t.uncertain : item.kind === 'legend' ? t.traditional : t.hour, yearsOf(item)) +
      detail(item.approx ? t.near : t.location, coord(item.lat, 'lat') + ' · ' + coord(item.lon, 'lon'))
    : detail(t.period, yearsOf(item)) +
      detail(t.area, '≈ ' + item.area.toLocaleString('en-US') + ' km²') +
      (isDispute(item)
        ? detail(t.parties, item.parties.map(participant).join(' · ')) +
          (item.administrator ? detail(t.administrator, participant(item.administrator)) : '')
        : '') +
      (item.memberOf
        ? detail(
            t.part,
            item.memberOf
              .split(';')
              .map((n) => names[n.trim()] || n.trim())
              .join(', '),
          )
        : '')
  panel.innerHTML = `<div class="panel-top">${i(event ? eventIcon(item) : 'Flag', 16)} ${event ? t[item.kind || 'battle'] : isDispute(item) ? t.disputed : isClaim(item) ? t.claim : item.region ? t[item.region] : t.flag} ${btn('dismiss-panel', 'X', t.close)}</div>
    <h2>${esc(nameOf(item))}</h2>${event && warName(item) ? '<div class="war">' + esc(warName(item)) + '</div>' : ''}
    <dl>${content}</dl>
    <div class="related" id="related">${regional.length ? `<button id="regional" type="button">${t.battles} · ${yearText(year)} (${regional.length}) ${i('ChevronRight', 15)}</button>` : ''}</div>
    ${linked.size ? `<div class="related"><button id="changes" type="button">${t.changes} (${linked.size}) ${i('ChevronRight', 15)}</button></div>` : ''}
    ${northeast ? '<p>' + t.northeast + '</p>' : ''}
    ${highlight ? '<p>' + esc(highlight.summary) + '</p>' : ''}
    ${!event ? '<p>' + (item.id === -1 ? t.claimNote : isDispute(item) ? t.disputeNote : isClaim(item) ? names._note : item.region === 'warlord' ? t.warlordNote : item.region ? t.coreNote : t.info) + '</p>' : ''}
    ${event && (item.kind === 'war' || item.kind === 'campaign') ? '<p>' + t.warNote + '</p>' : ''}
    ${event && item.uncertain && item.end ? '<p>' + t.estimateNote + '</p>' : ''}
    <div class="links">
    ${!event && item.reference ? link(item.reference, t.source) : ''}
    ${northeast ? link('https://history.state.gov/historicaldocuments/frus1946v09/d497', 'FRUS 1946') + link('https://history.state.gov/historicaldocuments/frus1947v07/d521', 'FRUS 1947') : ''}
    ${korea ? link('https://history.state.gov/historicaldocuments/frus1948v06/d776', 'FRUS 1948') : ''}
    ${(event || isClaim(item)) && item.source ? link(item.source, event && item.kind === 'legend' ? t.traditional : t.source) : ''}
    ${!event && item.name === 'United States of America' && year >= 1783 && year < 1898 ? link('https://publications.newberry.org/ahcb/downloads/united_states.html', 'Newberry Library') : ''}
    ${highlight ? link(highlight.url, t.source) : ''}
    ${article && (!highlight || decodeURI(article) !== decodeURI(highlight.url)) ? link(article, t.articles) : ''}
    ${qid ? link('https://www.wikidata.org/wiki/' + encodeURIComponent(qid), t.ref) : ''}</div>`
  if (linked.size && !event)
    $('changes').onclick = () =>
      list(
        'battles',
        battles.filter((e) => linked.has(e.id)).sort((a, b) => a.year - b.year),
        label(item) + ' · ',
        true,
      )
  if (
    event &&
    (changes.some((c) => c.ids.includes(item.id)) ||
      (item.kind !== 'war' && item.kind !== 'legend' && item.kind !== 'milestone' && item.kind !== 'birth'))
  )
    void comparison(item, $('related')).catch(() => {})
  if (!event && regional.length) $('regional').onclick = () => list('battles', regional, label(item) + ' · ')
  $('dismiss-panel').onclick = () => {
    closeDetails()
    syncUrl()
  }
  panel.hidden = false
  panel.scrollTop = 0
  atlas.classList.add('details-open')
}
async function focus(entry: Battle | BorderEntry, fly = true) {
  track.pause()
  if ('year' in entry) {
    if (year < entry.year || year > (entry.end ?? entry.year)) if (!(await setYear(entry.year))) return
    selected = entry
    turnOn(entry.kind === 'birth' ? 'births' : entry.kind === 'milestone' ? 'milestones' : 'battles')
  } else {
    if (!active(entry, year)) if (!(await setYear(clamp(year, entry.from, entry.to)))) return
    selected =
      entry.id < 0
        ? (claims.find((c) => c.id === entry.id) ?? null)
        : (borders.find((b) => b.id === entry.id) ?? null)
    if (entry.id < 0) turnOn(isDispute(entry) ? 'disputes' : 'claims')
    turnOn('political')
  }
  if (!selected) return
  hover(null, 0, 0)
  describe(selected)
  globe.select(selected)
  if (fly || matchMedia('(max-width:740px)').matches)
    globe.fly(
      selected,
      'year' in selected
        ? selected.kind === 'legend'
          ? 10
          : selected.lon > 19 && selected.lon < 29 && selected.lat > 34 && selected.lat < 42
            ? 5.5
            : 3.2
        : clamp(2700 / Math.sqrt(selected.area), 1.35, 7),
    )
  syncUrl()
}
const layers = {
  political: t.political,
  claims: t.claim,
  disputes: t.disputed,
  births: t.birth,
  labels: t.labels,
  battles: t.markers,
  milestones: t.milestone,
  grid: t.grid,
}
type Layer = keyof typeof layers
const hidden = new Set<Layer>()
function turnOn(key: Layer) {
  hidden.delete(key)
  globe.layer(key, true)
}
function closeMenu() {
  menu.hidden = true
  for (const key of ['language', 'layers']) $(key).setAttribute('aria-expanded', 'false')
}
function openMenu(key: 'language' | 'layers') {
  const open = $(key).getAttribute('aria-expanded') === 'true'
  closeMenu()
  if (open) return
  $(key).setAttribute('aria-expanded', 'true')
  menu.hidden = false
  const query = esc(
    location.search ||
      (atlas.dataset.battle && selected?.id === atlas.dataset.battle ? '?battle=' + selected.id : ''),
  )
  menu.dataset.kind = key
  menu.innerHTML =
    key === 'layers'
      ? Object.entries(layers)
          .map(
            ([k, v]) =>
              `<button role="switch" aria-checked="${!hidden.has(k as Layer)}" data-layer="${k}">${k === 'births' ? i('UserRound', 15) : k === 'disputes' ? '<span class="hatch"></span>' : k === 'milestones' ? i('Star', 15) : k === 'battles' ? i('Swords', 15) : ''}${v}<b></b></button>`,
          )
          .join('')
      : locales
          .map(
            (code) =>
              `<a href="${root}${prefix(code)}${query}" lang="${tag(code)}" ${lang === code ? 'aria-current="true"' : ''}>${languages[code]}${lang === code ? i('Check', 16) : ''}</a>`,
          )
          .join('')
  menu.scrollTop = 0
}
menu.onclick = (e) => {
  const button = (e.target as HTMLElement).closest('button')
  const key = button?.dataset.layer as Layer
  if (!key) return
  if (hidden.has(key)) turnOn(key)
  else {
    hidden.add(key)
    globe.layer(key, false)
  }
  button!.setAttribute('aria-checked', String(!hidden.has(key)))
}
function bind() {
  $('year').onclick = $('jump').onclick = jump
  $('picks').onclick = (e) => {
    const b = (e.target as HTMLElement).closest('button')
    if (b) void focus(events[Number(b.dataset.pick)])
  }
  $('layers').onclick = () => openMenu('layers')
  $('language').onclick = () => openMenu('language')
  document.addEventListener('pointerdown', (e) => {
    if (!$('options').contains(e.target as Node)) closeMenu()
  })
  for (const key of ['countries', 'battles', 'search'] as const) $(key).onclick = () => list(key)
  $('mobile-events').onclick = $('view-all').onclick = () => list('battles')
  $('plus').onclick = () => globe.zoom(1)
  $('minus').onclick = () => globe.zoom(-1)
  $('reset').onclick = () => {
    closeDetails()
    globe.home()
    syncUrl()
  }
  const expand = $('expand')
  expand.hidden = !document.fullscreenEnabled
  expand.onclick = async () => {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  }
  document.onfullscreenchange = () => {
    const full = !!document.fullscreenElement
    expand.innerHTML = i(full ? 'Minimize' : 'Maximize')
    expand.title = full ? t.exit : t.fullscreen
    expand.setAttribute('aria-label', expand.title)
  }
  dialog.addEventListener('pointerdown', (e) => {
    const r = dialog.getBoundingClientRect()
    if (e.clientY < r.top || e.clientY > r.bottom || e.clientX < r.left || e.clientX > r.right) dialog.close()
  })
  document.addEventListener('keydown', (e) => {
    if (!dialog.open) {
      if (e.key === '/' && !e.metaKey && !e.ctrlKey) {
        e.preventDefault()
        list('search')
      }
      if (e.key === 'Escape') {
        if (!menu.hidden) closeMenu()
        else if (selected) {
          closeDetails()
          syncUrl()
        }
      }
      if (e.code === 'Space' && e.target === document.body && scrollY === 0) {
        e.preventDefault()
        $('play').click()
      }
    }
  })
}
async function init() {
  const result = await Promise.all([
    loadBorderIndex(download),
    getJson('locale/' + lang + '.bin'),
    getJson('battles/events.bin'),
    getJson('claims.bin'),
    createGlobe(
      atlas,
      label,
      (item) => {
        if (item) void focus(item, false)
        else {
          closeDetails()
          syncUrl()
        }
      },
      hover,
    ),
  ])
  index = result[0]
  setNames(result[1].names)
  battles = (result[2] as Battle[]).sort(byRank)
  highlights = result[1].highlights
  claims = result[3]
  globe = result[4]
  const entry =
    battles.find((e) => e.id === (params.get('event') || params.get('battle') || atlas.dataset.battle)) ??
    [...claims, ...index].find((b) => String(b.id) === params.get('polity'))
  if (entry && !params.has('year')) year = 'year' in entry ? entry.year : entry.from
  if (!(await setYear(year, true))) return
  bind()
  atlas.classList.add('ready')
  if (entry) void focus(entry)
}
void init().catch(showError)
