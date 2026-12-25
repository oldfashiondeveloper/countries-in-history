import { first, last, calendar, serial, stepYear, clamp } from './model'
import { t, yearText, astronomical, displayYear } from './i18n'
import { icon } from './icons'

const globalYears = [
  first,
  -1000,
  1,
  500,
  1000,
  1300,
  1500,
  1600,
  1700,
  1750,
  1800,
  1850,
  1900,
  1930,
  1960,
  1990,
  last,
]

// Preserve 700 ms/year in the 30-year segments. Every full-range segment
// takes the same time regardless of how many calendar years it contains.
const segmentMs = 21_000

const start = serial(first)
const end = serial(last)
export function timeline(
  el: HTMLElement,
  year: number,
  change: (year: number) => void,
  prepare: (year: number) => void,
) {
  const track = el.querySelector<HTMLElement>('#track')!
  const ticks = el.querySelector<HTMLElement>('#ticks')!
  const play = el.querySelector<HTMLButtonElement>('#play')!
  const speed = el.querySelector<HTMLSelectElement>('#speed')!
  const scale = el.querySelector<HTMLSelectElement>('#scale')!
  let span = 0,
    bounds = globalYears.map(serial),
    playing = 0,
    moving = false
  function setBounds(center = serial(year)) {
    if (!span) bounds = globalYears.map(serial)
    else {
      const low = clamp(center - span / 2, start, end - span)
      bounds = Array.from({ length: 11 }, (_, i) => low + (i * span) / 10)
    }
    drawTicks()
  }
  function drawTicks() {
    const n = bounds.length - 1
    const gap = track.clientWidth / n
    const skip = gap < 19 ? 5 : gap < 29 ? 4 : gap < 39 ? 3 : gap < 63 ? 2 : 1
    let html = ''
    for (let i = 0; i <= n; i++) {
      const value = calendar(bounds[i])
      const label = i === n || (i % skip === 0 && n - i >= skip)
      html +=
        '<span class="tick' +
        (label ? ' major' : '') +
        '" style="left:' +
        (i * 100) / n +
        '%">' +
        (label ? (!astronomical && value === 1 && t.ce === 'AD' ? 'AD 1' : yearText(value)) : '') +
        '</span>'
      if (i < n && span !== 10)
        for (let j = 1; j < 5; j++) {
          html += '<i style="left:' + ((i + j / 5) * 100) / n + '%"></i>'
        }
    }
    ticks.innerHTML = html
    // BCE strings and digit widths vary considerably across locales.
    const labels = [...ticks.querySelectorAll<HTMLElement>('.major')]
    const boxes = labels.map((label) => label.getBoundingClientRect())
    const rightEdge = boxes.at(-1)!.left - 10
    let previous = boxes[0].right
    for (let j = 1; j < labels.length - 1; j++) {
      const box = boxes[j]
      if (box.left < previous + 10 || box.right > rightEdge) {
        labels[j].textContent = ''
        labels[j].classList.remove('major')
      } else previous = box.right
    }
    track.setAttribute('aria-valuemin', String(displayYear(calendar(bounds[0]))))
    track.setAttribute('aria-valuemax', String(displayYear(calendar(bounds[n]))))
  }
  function position(index: number) {
    const i = Math.max(0, bounds.findIndex((b) => b >= index) - 1)
    return i + (index - bounds[i]) / (bounds[i + 1] - bounds[i])
  }
  function dateAt(x: number) {
    const i = Math.min(Math.floor(x), bounds.length - 2)
    return bounds[i] + (x - i) * (bounds[i + 1] - bounds[i])
  }
  function paint(x: number) {
    track.style.setProperty('--pos', (100 * x) / (bounds.length - 1) + '%')
  }
  function show(next: number) {
    year = next
    const index = serial(year)
    if (index < bounds[0] || index > bounds.at(-1)!) setBounds()
    paint(position(index))
    track.setAttribute('aria-valuenow', String(displayYear(year)))
    track.setAttribute('aria-valuetext', yearText(year))
    el.querySelector<HTMLButtonElement>('#prev')!.disabled = year === first
    el.querySelector<HTMLButtonElement>('#next')!.disabled = year === last
    if (year === last) pause()
    else if (playing) prepare(year)
  }
  function pause() {
    cancelAnimationFrame(playing)
    paint(position(serial(year)))
    playing = 0
    play.innerHTML = icon('Play', 22)
    play.setAttribute('aria-label', t.play)
    play.title = t.play
  }
  function startPlaying() {
    if (playing) pause()
    if (year === last) change(first)
    play.innerHTML = icon('Pause', 22)
    play.setAttribute('aria-label', t.pause)
    play.title = t.pause
    prepare(year)
    let previous = performance.now()
    let x = position(serial(year))
    function frame() {
      const now = performance.now()
      const elapsed = (now - previous) * Number(speed.value)
      previous = now
      if (el.getAttribute('aria-busy') !== 'true') {
        // Advance in screen space. Sample one map per frame even when many
        // early years pass, keeping fractional progress between frames.
        const duration = span ? (400 * span) / (bounds.length - 1) : segmentMs
        x = Math.min(bounds.length - 1, x + elapsed / duration)
        const date = dateAt(x)
        const target = calendar(Math.floor(date + 1e-8))
        if (target !== year) change(target)
        if (span && x === bounds.length - 1 && year !== last) {
          setBounds()
          x = position(serial(year))
        }
        paint(x)
      }
      if (playing) playing = requestAnimationFrame(frame)
    }
    playing = requestAnimationFrame(frame)
  }
  function move(e: PointerEvent) {
    const box = track.getBoundingClientRect()
    const x = clamp((e.clientX - box.left) / box.width, 0, 1) * (bounds.length - 1)
    const y = calendar(Math.round(dateAt(x)))
    if (y !== year) change(y)
  }
  track.onpointerdown = (e) => {
    if (e.button !== 0) return
    track.setPointerCapture(e.pointerId)
    pause()
    moving = true
    move(e)
  }
  track.onpointermove = (e) => {
    if (moving) move(e)
  }
  track.onpointerup = track.onpointercancel = () => {
    moving = false
  }
  track.onkeydown = (e) => {
    const actions: Record<string, number> = {
      ArrowLeft: -1,
      ArrowRight: 1,
      ArrowDown: -1,
      ArrowUp: 1,
      PageUp: 10,
      PageDown: -10,
    }
    if (e.key in actions || e.key === 'Home' || e.key === 'End') {
      e.preventDefault()
      pause()
      change(e.key === 'Home' ? first : e.key === 'End' ? last : stepYear(year, actions[e.key]))
    }
  }
  el.querySelector<HTMLButtonElement>('#prev')!.onclick = () => {
    pause()
    change(stepYear(year, -1))
  }
  el.querySelector<HTMLButtonElement>('#next')!.onclick = () => {
    pause()
    change(stepYear(year, 1))
  }
  play.onclick = () => (playing ? pause() : startPlaying())
  scale.onchange = () => {
    span = Number(scale.value)
    setBounds()
    show(year)
    if (playing) startPlaying()
  }
  new ResizeObserver(drawTicks).observe(track)
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause()
  })
  drawTicks()
  show(year)
  return { show, pause, drawTicks, isPlaying: () => !!playing }
}
