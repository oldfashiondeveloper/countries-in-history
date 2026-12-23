import type { Border, Point } from './model'

type Anchor = Point & { span: number }
const cache = new WeakMap<Border['coordinates'], Anchor[]>()

// Each horizontal cut yields interior intervals in even/odd order, including
// holes. Keep several alternatives per island so overseas territories remain
// discoverable when the main label is off screen or covered by an event.
export function alternativeAnchors({ coordinates }: Border) {
  const cached = cache.get(coordinates)
  if (cached) return cached
  const components = coordinates
    .map((rings) => {
      let left = 180,
        right = -180,
        bottom = 90,
        top = -90
      for (const [x, y] of rings[0]) {
        left = Math.min(left, x)
        right = Math.max(right, x)
        bottom = Math.min(bottom, y)
        top = Math.max(top, y)
      }
      return { rings, bottom, top, size: (right - left) * (top - bottom) }
    })
    .sort((a, b) => b.size - a.size)
  const points: Anchor[] = []
  for (const { rings, bottom, top, size } of components.slice(0, 12)) {
    const cuts: { lat: number; left: number; width: number }[] = []
    for (const fraction of [0.5, 0.32, 0.68, 0.15, 0.85]) {
      const lat = bottom + (top - bottom) * fraction
      const crossings: number[] = []
      for (const ring of rings) {
        for (let i = 1; i < ring.length; i++) {
          const a = ring[i - 1],
            b = ring[i]
          if (a[1] > lat !== b[1] > lat) crossings.push(a[0] + ((lat - a[1]) * (b[0] - a[0])) / (b[1] - a[1]))
        }
      }
      crossings.sort((a, b) => a - b)
      for (let i = 1; i < crossings.length; i += 2) {
        const width = crossings[i] - crossings[i - 1]
        if (width > 0) cuts.push({ lat, left: crossings[i - 1], width })
      }
    }
    cuts.sort((a, b) => b.width - a.width)
    for (const [i, cut] of cuts.slice(0, 5).entries()) {
      for (const fraction of i < 3 ? [0.5, 0.23, 0.77] : [0.5])
        points.push({ span: Math.sqrt(size), lat: cut.lat, lon: cut.left + fraction * cut.width })
    }
  }
  cache.set(coordinates, points)
  return points
}
