import { prefix } from './languages'
import { t, zh, lang } from './i18n'
import { icon as i, type IconName } from './icons'

export function btn(id: string, name: IconName, title: string, size = 19) {
  return `<button id="${id}" title="${title}" aria-label="${title}">${i(name, size)}</button>`
}
const down = i('ChevronDown', 14)
export const layout = `
  <div id="glow"></div><canvas id="earth"></canvas><canvas id="map" tabindex="0" aria-label="${t.globe}"></canvas>
  <header>
    <a class="brand" href="${import.meta.env.BASE_URL}${prefix(lang)}" aria-label="Country History · ChronoAtlas">
      <img src="${import.meta.env.BASE_URL}mark.svg" width="46" height="46" alt="">
      <span>${zh ? t.title : 'Country <em>History</em>'}</span>
    </a>
    <button id="search" aria-label="${t.search}">${i('Search', 19)}<span>${t.search}</span><kbd>/</kbd></button>
    <div id="options">
      <button id="layers" aria-label="${t.layers}" aria-expanded="false">${i('Layers', 19)}<span>${t.layers}</span></button>
      <div class="divider"></div>
      <button id="language" aria-label="${t.language}" aria-expanded="false">${i('Globe2', 19)}<span>${t.language}</span>${down}</button>
      <a class="help" href="#faq" aria-label="${t.help}" title="${t.help}">${i('CircleHelp', 21)}</a>
      <div id="menu" class="glass" hidden></div>
    </div>
  </header>
  <div id="summary">
    <button id="year" title="${t.year}" aria-label="${t.year}">
      <span class="eyebrow"><span id="era"></span><span class="flourish"></span></span>
      <span class="date"><strong></strong> <span id="suffix"></span>${down}</span>
    </button>
    <div class="stats">
      <button id="countries">${i('Flag', 16)}<span id="total"></span> ${t.countries}</button>
      <button id="battles">${i('CalendarDays', 17)}<span id="count"></span> ${t.battles}</button>
    </div>
    <section id="key">
      <h2>${t.featured}</h2><div id="picks"></div>
      <button id="view-all">${t.allBattles}${i('ArrowRight', 16)}</button>
    </section>
  </div>
  <aside id="panel" class="glass" hidden></aside>
  <button id="mobile-events" class="glass">${i('CalendarDays', 16)} ${t.featured} ${i('ChevronRight', 13)}</button>
  <div id="tools">
    <img class="compass" src="${import.meta.env.BASE_URL}compass.svg" alt="">
    <div>${btn('plus', 'Plus', t.plus, 21)}${btn('minus', 'Minus', t.minus, 21)}</div>
    ${btn('reset', 'LocateFixed', t.home, 21)}
    ${btn('expand', 'Maximize', t.fullscreen, 19)}
  </div>
  <div id="tooltip" hidden></div>
  <div id="progress">
    <div class="startup">
      <img src="${import.meta.env.BASE_URL}mark.svg" width="62" height="62" alt="">
      <strong>${t.title}</strong>
      <div><label for="download">${t.loading}</label><span id="percent" aria-hidden="true">0%</span></div>
      <progress id="download" value="0" max="100"></progress>
    </div>
  </div>
  <div id="bottom">
    <div id="timeline" class="glass" aria-label="${t.time}">
      <div class="player">
        ${btn('prev', 'SkipBack', t.prev, 17)}${btn('play', 'Play', t.play, 22)}${btn('next', 'SkipForward', t.next, 17)}
        <label class="select speed"><select id="speed" aria-label="${t.speed}">
          ${[0.5, 1, 2, 5, 10, 20].map((n) => '<option value="' + n + '" ' + (n === 1 ? 'selected' : '') + '>' + n + '×</option>').join('')}
        </select>${down}</label>
      </div>
      <div id="track" role="slider" tabindex="0" aria-label="${t.time}"><div class="line"></div><div id="ticks"></div><b></b></div>
      <label class="select range"><select id="scale" aria-label="${t.span}">
        <option value="0">${t.full}</option>${[1000, 500, 100, 10].map((n) => '<option value="' + n + '">' + n + ' ' + t.years + '</option>').join('')}
      </select>${down}</label>
      ${btn('jump', 'CalendarDays', t.year, 19)}
    </div>
    <div id="hints"><span class="desktop">${i('Hand', 15)}${t.drag} <b>·</b> ${i('Mouse', 15)}${t.pinch}</span>
    <a href="#faq">${t.guide} ${i('ChevronDown', 15)}</a><span id="coordinates"></span></div>
  </div>
  <dialog id="popup" class="glass"></dialog>
`
