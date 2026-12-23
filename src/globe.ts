import { geoOrthographic, geoPath, geoContains } from 'd3-geo'
import { alternativeAnchors } from './anchors'
import { isClaim, type Claim } from './claim'
import { renderer, rad, type View } from './renderer'
import { clamp, colorOf, wrap, type Battle, type Border, type Point } from './model'

type Item = Battle | Border
type Hit = { x: number; y: number; r: number; item: Item }
type Layer = 'political' | 'disputes' | 'births' | 'claims' | 'labels' | 'battles' | 'milestones' | 'grid'
const home = { lon: 73, lat: 28, zoom: 1 }
const person = new Path2D('M17 8a5 5 0 1 1-10 0 5 5 0 1 1 10 0M4 22v-2a5 5 0 0 1 5-5h6a5 5 0 0 1 5 5v2')
const star = new Path2D('M12 1.8l3.2 6.7 7.3 1-5.3 5.2 1.3 7.1-6.5-3.4-6.5 3.4 1.3-7.1-5.3-5.2 7.3-1Z')
const book = new Path2D('M2 4q5-2 10 1q5-3 10-1v15q-5-2-10 1q-5-3-10-1ZM12 5v15')
const flag = new Path2D('M5 22V3q3-2 7 0t8 0v11q-4 2-8 0t-7 0')
const swords = new Path2D(
  'M3 3h3l11.5 11.5-3 3L3 6Z M13 19l6-6m-3 3 5 5 M14.5 6.5 18 3h3v3l-3.5 3.5 M7 14l3 3m-5-4 6 6m-3-3-5 5 M7 14l3-3 M10 17l3-3',
)
const shape = (row: Border) => ({ type: 'MultiPolygon' as const, coordinates: row.coordinates })

export async function createGlobe(
  el: HTMLElement,
  getLabel: (entry: Border, short: boolean) => string,
  onSelect: (e: Item | null) => void,
  hover: (item: Item | null, x: number, y: number) => void,
) {
  const base = el.querySelector<HTMLCanvasElement>('#earth')!
  const overlay = el.querySelector<HTMLCanvasElement>('#map')!
  const glow = el.querySelector<HTMLElement>('#glow')!
  const ctx = overlay.getContext('2d')!
  const tile = document.createElement('canvas')
  tile.width = tile.height = 14
  const ink = tile.getContext('2d')!
  ink.fillStyle = '#6b579938'
  ink.fillRect(0, 0, 14, 14)
  ink.lineWidth = 3
  for (const offset of [0, 7, 14, 21, 28]) {
    ink.strokeStyle = offset % 14 === 0 ? '#fff0c0c9' : '#533980ad'
    ink.beginPath()
    ink.moveTo(offset, 0)
    ink.lineTo(0, offset)
    ink.stroke()
  }
  const hatch = ctx.createPattern(tile, 'repeat')!
  const engine = await renderer(base)
  const v: View = {
    ...home,
    x: 0,
    y: 0,
    radius: 1,
    ratio: 1,
    width: 1,
    height: 1,
    grid: true,
    political: true,
  }
  const projection = geoOrthographic().clipAngle(89.98).precision(0.25)
  const path = geoPath(projection, ctx)
  let borders: Border[] = [],
    events: Battle[] = [],
    selected: Item | null = null
  let zoom = 1,
    size = 1,
    frame = 0,
    animation = 0,
    settled = 0
  let hits: Hit[] = [],
    claims: Claim[] = []
  const layers = {
    political: true,
    claims: true,
    disputes: true,
    births: true,
    labels: true,
    battles: true,
    milestones: true,
    grid: true,
  }
  const coordLabel = el.querySelector<HTMLElement>('#coordinates')!
  const occupied: number[][] = []
  function position(pt: Point) {
    const a = (pt.lon - v.lon) * rad,
      b = pt.lat * rad,
      c = v.lat * rad
    const z = Math.sin(b) * Math.sin(c) + Math.cos(b) * Math.cos(c) * Math.cos(a)
    if (z < 0.08) return null
    const x = v.x + v.radius * Math.cos(b) * Math.sin(a)
    const y = v.y - v.radius * (Math.sin(b) * Math.cos(c) - Math.cos(b) * Math.sin(c) * Math.cos(a))
    return x < 2 || x > v.width - 2 || y < 2 || y > v.height - 2 ? null : { x, y, z }
  }
  function collides(x: number, y: number, w: number, h: number) {
    return occupied.some(([ox, oy, ow, oh]) => Math.abs(x - ox) < w + ow && Math.abs(y - oy) < h + oh)
  }
  const showClaim = (entry: Claim) => (entry.parties ? layers.disputes : layers.claims)
  function markers() {
    if (!layers.battles && !layers.milestones && !layers.births) return
    const mobile = v.width < 700
    const maxMarkers = Math.max(7, Math.min(45, Math.round((size / 21) * zoom ** 0.75)))
    let count = 0
    for (const item of selected && 'year' in selected ? [selected, ...events] : events) {
      const milestone = item.kind === 'milestone'
      const birth = item.kind === 'birth'
      if (!(birth ? layers.births : milestone ? layers.milestones : layers.battles)) continue
      const point = position(item)
      if (!point) continue
      const { x, y, z } = point
      const focused = item === selected
      const legend = item.kind === 'legend'
      const transfer = item.kind === 'transfer'
      if (focused && hits.some((h) => h.item === item)) continue
      if (
        !focused &&
        (z < 0.23 || count >= maxMarkers || collides(x, y, Math.max(14, 22 / zoom), Math.max(14, 22 / zoom)))
      )
        continue
      const r = focused ? 16 : mobile ? 10.5 : 12
      occupied.push([x, y, r + 2, r + 2])
      hits.push({ x, y, r: r + 6, item })
      count++
      ctx.save()
      ctx.translate(x, y)
      ctx.beginPath()
      ctx.arc(0, 0, r + 4, 0, Math.PI * 2)
      ctx.fillStyle = birth
        ? '#c299fe77'
        : milestone
          ? 'rgba(60,227,191,.42)'
          : legend
            ? 'rgba(218,160,62,.4)'
            : transfer
              ? 'rgba(83,180,222,.4)'
              : 'rgba(229,81,52,.33)'
      ctx.fill()
      ctx.beginPath()
      ctx.arc(0, 0, r, 0, Math.PI * 2)
      ctx.fillStyle = birth
        ? '#654393'
        : milestone
          ? '#096558'
          : legend
            ? '#885311'
            : transfer
              ? '#12628c'
              : focused
                ? '#ed532c'
                : '#ad3729'
      ctx.shadowColor = '#411600aa'
      ctx.shadowBlur = 5
      ctx.fill()
      ctx.shadowBlur = 0
      ctx.strokeStyle = focused
        ? '#ffffff'
        : birth
          ? '#ead0ff'
          : milestone
            ? '#a3ffe7'
            : transfer
              ? '#97dbff'
              : '#ffb487'
      ctx.lineWidth = focused ? 2 : 1.2
      ctx.stroke()
      ctx.scale(r / 17, r / 17)
      ctx.translate(-12, -12)
      ctx.strokeStyle = '#fff6dc'
      ctx.lineWidth = 1.85
      ctx.lineCap = 'round'
      ctx.lineJoin = 'round'
      ctx.stroke(birth ? person : milestone ? star : legend ? book : transfer ? flag : swords)
      ctx.restore()
    }
  }
  // A colonial claim can cover a differently dated base polygon. Cache
  // containment by anchor and overlay so panning never repeats the query.
  const covers = new WeakMap<Point, Map<Claim, boolean>>()
  function underOverlay(anchor: Point, overlays: Claim[]) {
    let known = covers.get(anchor)
    if (!known) covers.set(anchor, (known = new Map()))
    return overlays.some((overlay) => {
      if (!known.has(overlay)) known.set(overlay, geoContains(shape(overlay), [anchor.lon, anchor.lat]))
      return known.get(overlay)
    })
  }
  const obstacles = Array.from(el.querySelectorAll<HTMLElement>('header,#summary,#panel,#bottom,#tools'))
  function labels() {
    if (!layers.labels) return
    const origin = el.getBoundingClientRect()
    for (const obstacle of obstacles) {
      if (obstacle.hidden || (obstacle.id === 'summary' && selected && v.width > 740)) continue
      const rect = obstacle.getBoundingClientRect()
      if (rect.width && rect.height)
        occupied.push([
          rect.left - origin.left + rect.width / 2,
          rect.top - origin.top + rect.height / 2,
          rect.width / 2,
          rect.height / 2,
        ])
    }
    ctx.textBaseline = 'middle'
    ctx.textAlign = 'center'
    ctx.lineJoin = 'round'
    const overlays = (layers.political ? claims.filter(showClaim) : []).sort((a, b) => b.area - a.area)
    const places = [...overlays, ...borders]
    if (selected && 'from' in selected) {
      const i = places.indexOf(selected)
      if (i > 0) places.unshift(...places.splice(i, 1))
    }
    for (const item of places) {
      const extent = (Math.sqrt(item.area) * v.radius) / 6371
      const focused = selected === item
      if (!focused && extent < (zoom < 1.4 ? 12 : 6)) continue
      const text = getLabel(item, zoom < 2.1 || extent < 52 || item.region === 'warlord')
      const font = clamp(11 + extent / 30, 11.5, v.width < 600 ? 14 : 17)
      ctx.font = '500 ' + font + 'px "Songti SC","Times New Roman","Noto Serif CJK SC",serif'
      ctx.letterSpacing = extent > 100 && v.width > 600 ? '1.5px' : '.3px'
      const width = ctx.measureText(text).width
      const threshold = focused ? 0 : width * (zoom < 1.4 ? 0.32 : zoom < 2.8 ? 0.22 : 0.14)
      if (extent < threshold) continue
      const half = width / 2 + 3,
        height = font * 0.62
      function fits(x: number, y: number) {
        return (
          x >= half &&
          x <= v.width - half &&
          y >= height &&
          y <= v.height - height &&
          Math.hypot(Math.abs(x - v.x) + half, Math.abs(y - v.y) + height) < v.radius - 1 &&
          !collides(x, y, half, height)
        )
      }
      const exposed = (anchor: Point) =>
        focused || isClaim(item) || item.region || !overlays.length || !underOverlay(anchor, overlays)
      const primary = position(item)
      let point =
        primary && extent * Math.sqrt(primary.z) >= threshold && fits(primary.x, primary.y) && exposed(item)
          ? primary
          : null
      if (!point && (extent > 22 || focused || item.area > 45000)) {
        for (const anchor of alternativeAnchors(item)) {
          if (anchor.span * rad * v.radius < Math.min(12, threshold)) continue
          const alt = position(anchor)
          if (alt && extent * Math.sqrt(alt.z) >= threshold && fits(alt.x, alt.y) && exposed(anchor)) {
            point = alt
            break
          }
        }
      }
      // Show a small territory's name beside a marker occupying its center.
      if (
        !point &&
        primary &&
        (zoom >= 2.5 || focused) &&
        extent * Math.sqrt(primary.z) >= threshold &&
        exposed(item) &&
        hits.some((h) => Math.hypot(h.x - primary.x, h.y - primary.y) < h.r + 3)
      ) {
        for (const dy of [-26, 26]) {
          if (fits(primary.x, primary.y + dy)) {
            point = { ...primary, y: primary.y + dy }
            break
          }
        }
      }
      if (!point) continue
      const { x, y } = point
      occupied.push([x, y, half, height + 2])
      ctx.shadowBlur = 3
      ctx.shadowColor = '#1a1615'
      ctx.lineWidth = 2.3
      ctx.strokeStyle = 'rgba(33,27,23,.56)'
      ctx.strokeText(text, x, y)
      ctx.fillStyle = '#fff8e5'
      ctx.fillText(text, x, y)
      ctx.shadowBlur = 0
    }
  }
  function draw() {
    frame = 0
    v.radius = size * zoom
    if (v.width <= 740 && v.height >= 490) {
      const panel = el.querySelector<HTMLElement>('#panel')!
      v.y =
        selected && !panel.hidden
          ? Math.max(130, (114 + panel.offsetTop) / 2)
          : (v.height +
              151 -
              219 -
              parseFloat(getComputedStyle(el.querySelector('#bottom')!).paddingBottom)) /
            2
    }
    projection.scale(v.radius).translate([v.x, v.y]).rotate([-v.lon, -v.lat])
    el.classList.toggle('magnified', zoom > 1.18)
    const diameter = 2 * v.radius
    glow.style.cssText =
      '--diameter:' +
      diameter +
      'px;left:' +
      v.x +
      'px;top:' +
      v.y +
      'px;visibility:' +
      (diameter > Math.hypot(v.width, v.height) * 1.4 ? 'hidden' : 'visible')
    engine.draw(v)
    ctx.clearRect(0, 0, v.width, v.height)
    ctx.lineJoin = 'round'
    if (layers.political) {
      ctx.beginPath()
      for (const row of borders) if (!row.region) path(shape(row))
      ctx.strokeStyle = 'rgba(36,28,26,.76)'
      ctx.lineWidth = zoom < 1.5 ? 1.65 : 2.3
      ctx.stroke()
      ctx.strokeStyle = 'rgba(255,232,183,.8)'
      ctx.lineWidth = zoom < 1.5 ? 0.74 : 1.2
      ctx.stroke()
      ctx.save()
      ctx.beginPath()
      for (const row of borders) if (row.region) path(shape(row))
      ctx.setLineDash([2.5, 3])
      ctx.strokeStyle = 'rgba(35,25,21,.85)'
      ctx.lineWidth = 2.2
      ctx.stroke()
      ctx.strokeStyle = '#ffe7b5'
      ctx.lineWidth = 1
      ctx.stroke()
      ctx.restore()
      for (const claim of claims) {
        if (!showClaim(claim)) continue
        ctx.save()
        ctx.beginPath()
        path(shape(claim))
        ctx.fillStyle = claim.parties ? hatch : colorOf(claim.name) + 'bb'
        ctx.fill()
        ctx.setLineDash([5, 3])
        ctx.lineWidth = 1.6
        ctx.strokeStyle = claim.parties ? '#392a50' : '#ffe3a6'
        ctx.stroke()
        ctx.restore()
      }
      if (selected && 'from' in selected && (!isClaim(selected) || showClaim(selected))) {
        ctx.beginPath()
        path(shape(selected))
        ctx.fillStyle = '#ffdf8044'
        ctx.fill('evenodd')
        ctx.strokeStyle = '#fff2b0'
        ctx.lineWidth = 2.25
        if (selected.region || isClaim(selected)) ctx.setLineDash([5, 3])
        ctx.stroke()
        ctx.setLineDash([])
      }
    }
    occupied.length = 0
    hits = []
    markers()
    labels()
    coordLabel.textContent =
      Math.abs(v.lat).toFixed(2) +
      '° ' +
      (v.lat < 0 ? 'S' : 'N') +
      '   ' +
      Math.abs(v.lon).toFixed(2) +
      '° ' +
      (v.lon < 0 ? 'W' : 'E')
  }
  function invalidate() {
    if (!frame) frame = requestAnimationFrame(draw)
  }
  function resize() {
    v.width = el.clientWidth
    v.height = el.clientHeight
    const small = v.width <= 740
    const landscape = v.height < 490 && v.width > v.height
    v.ratio = Math.min(devicePixelRatio || 1, 2)
    const top = landscape ? 49 : small ? 151 : 84
    const safeBottom = parseFloat(getComputedStyle(el.querySelector('#bottom')!).paddingBottom)
    const bottom = landscape ? 75 : small ? 219 + safeBottom : 170
    v.x = v.width * (small && !landscape ? 0.5 : landscape ? 0.535 : clamp(0.5 + 58 / v.width, 0.52, 0.585))
    v.y = (v.height + top - bottom) / 2
    size = Math.min(
      (v.height - top - bottom) / 2,
      small && !landscape ? v.width * 0.476 : Math.min(v.width * 0.293, v.x - Math.min(244, v.width * 0.3)),
    )
    size = Math.max(96, size)
    for (const c of [base, overlay]) {
      const dpr = c === base && !engine.accelerated ? 1 : v.ratio
      c.width = Math.round(v.width * dpr)
      c.height = Math.round(v.height * dpr)
    }
    ctx.setTransform(v.ratio, 0, 0, v.ratio, 0, 0)
    invalidate()
  }
  function stop() {
    cancelAnimationFrame(animation)
    animation = 0
  }
  function fly(to: Point, level = zoom) {
    stop()
    const start = performance.now(),
      a = v.lon,
      b = v.lat,
      d = zoom
    const duration = matchMedia('(prefers-reduced-motion: reduce)').matches
      ? 0
      : to.lon === a && to.lat === b
        ? 220
        : 680
    const travel = wrap(to.lon - a)
    const step = (now: number) => {
      const t = duration ? clamp((now - start) / duration, 0, 1) : 1
      const ease = t * t * (3 - 2 * t)
      v.lon = wrap(a + travel * ease)
      v.lat = b + (to.lat - b) * ease
      zoom = d + (clamp(level, 0.72, 22) - d) * ease
      invalidate()
      if (t < 1) animation = requestAnimationFrame(step)
      else animation = 0
    }
    animation = requestAnimationFrame(step)
  }
  function drag(dx: number, dy: number) {
    v.lon = wrap(v.lon - dx / (v.radius * rad * Math.max(0.25, Math.cos(v.lat * rad))))
    v.lat = clamp(v.lat + dy / (v.radius * rad), -90, 90)
    invalidate()
  }
  function changeZoom(factor: number, x = v.x, y = v.y) {
    stop()
    const updated = clamp(zoom * factor, 0.72, 22)
    const diff = (updated - zoom) / updated
    zoom = updated
    drag((v.x - x) * diff, (v.y - y) * diff)
  }
  const pointers = new Map<number, [number, number]>()
  let startX = 0,
    startY = 0,
    moved = false
  const xy = (e: { clientX: number; clientY: number }): [number, number] => {
    const box = overlay.getBoundingClientRect()
    return [e.clientX - box.left, e.clientY - box.top]
  }
  function pick(x: number, y: number) {
    const hit = hits.find((hit) => Math.hypot(x - hit.x, y - hit.y) < hit.r)
    if (hit) return hit.item
    if (!v.political || Math.hypot(x - v.x, y - v.y) > v.radius) return null
    const ll = projection.invert!([x, y])
    if (ll && claims.length) {
      const dispute = claims.find((c) => c.parties && layers.disputes && geoContains(shape(c), ll))
      if (dispute) return dispute
      const local = borders.find((b) => b.region && geoContains(shape(b), ll))
      if (local) return local
      const claim = claims.find((c) => !c.parties && layers.claims && geoContains(shape(c), ll))
      if (claim) return claim
    }
    return ll ? (borders.find((b) => geoContains(shape(b), ll)) ?? null) : null
  }
  overlay.onpointerdown = (e) => {
    if (e.button !== 0) return
    stop()
    hover(null, 0, 0)
    overlay.setPointerCapture(e.pointerId)
    const pt = xy(e)
    pointers.set(e.pointerId, pt)
    moved = pointers.size > 1
    ;[startX, startY] = pt
  }
  overlay.onpointermove = (e) => {
    const [x, y] = xy(e)
    const old = pointers.get(e.pointerId)
    if (!old) {
      if (e.pointerType === 'mouse' && !pointers.size) {
        cancelAnimationFrame(settled)
        settled = requestAnimationFrame(() => {
          const item = pick(x, y)
          overlay.style.cursor = item ? 'pointer' : 'grab'
          hover(item, x, y)
        })
      }
      return
    }
    pointers.set(e.pointerId, [x, y])
    if (pointers.size > 1) {
      const other = [...pointers].find(([id]) => id !== e.pointerId)![1]
      const distance = (a: number, b: number) => Math.hypot(a - other[0], b - other[1])
      changeZoom(distance(x, y) / Math.max(distance(...old), 1), (x + other[0]) / 2, (y + other[1]) / 2)
      drag((x - old[0]) / 2, (y - old[1]) / 2)
    } else {
      moved = moved || Math.hypot(x - startX, y - startY) > 4
      if (moved) drag(x - old[0], y - old[1])
    }
  }
  overlay.onpointerup = (e) => {
    if (pointers.has(e.pointerId) && !moved) onSelect(pick(...xy(e)))
    pointers.delete(e.pointerId)
  }
  overlay.onpointercancel = (e) => pointers.delete(e.pointerId)
  overlay.onpointerleave = () => {
    cancelAnimationFrame(settled)
    hover(null, 0, 0)
  }
  overlay.addEventListener(
    'wheel',
    (e) => {
      if (!e.ctrlKey && !e.metaKey && (scrollY > 0 || (e.deltaY > 0 && zoom <= 0.72))) return
      const [x, y] = xy(e)
      if (!e.ctrlKey && Math.hypot(x - v.x, y - v.y) > v.radius + 10) return
      e.preventDefault()
      hover(null, 0, 0)
      const delta = e.deltaY * (e.deltaMode === 1 ? 16 : 1)
      changeZoom(Math.exp(clamp(-delta * (e.ctrlKey ? 0.009 : 0.0017), -0.65, 0.65)), x, y)
    },
    { passive: false },
  )
  // Safari exposes trackpad magnification via GestureEvent. Touch uses pointers above.
  let gestureScale = 1
  for (const kind of ['gesturestart', 'gesturechange', 'gestureend']) {
    overlay.addEventListener(
      kind,
      (e) => {
        e.preventDefault()
        const event = e as Event & { scale: number }
        if (kind === 'gesturechange' && pointers.size < 2) changeZoom(event.scale / gestureScale)
        gestureScale = event.scale
      },
      { passive: false },
    )
  }
  overlay.onkeydown = (e) => {
    const motion: Record<string, [number, number]> = {
      ArrowLeft: [35, 0],
      ArrowRight: [-35, 0],
      ArrowUp: [0, 35],
      ArrowDown: [0, -35],
    }
    if (e.key in motion) {
      e.preventDefault()
      drag(...motion[e.key])
    }
    if (e.key === '+' || e.key === '=') changeZoom(1.25)
    if (e.key === '-') changeZoom(0.8)
  }
  base.addEventListener('webglcontextlost', (e) => e.preventDefault())
  base.addEventListener('webglcontextrestored', () => location.reload())
  new ResizeObserver(resize).observe(el)
  resize()
  engine.update([])
  return {
    fly,
    home: () => fly(home, 1),
    zoom: (dir: number) => fly(v, zoom * (dir > 0 ? 1.45 : 1 / 1.45)),
    layer: (key: Layer, state: boolean) => {
      layers[key] = state
      v.political = layers.political
      v.grid = layers.grid
      invalidate()
    },
    select: (item: Item | null) => {
      selected = item
      invalidate()
    },
    show: (rows: Border[], items: Battle[], overlay: Claim[]) => {
      claims = overlay
      if (borders !== rows) engine.update(rows)
      borders = rows
      events = items
      selected = null
      invalidate()
    },
  }
}
