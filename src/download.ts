// Fetch streams expose decoded bytes, which can differ from HTTP Content-Length.
// Use the build's file sizes so gzip, Brotli and cached responses are comparable.
declare const __DATA_PREFIX__: string
declare const __ASSET_BYTES__: Record<string, number>
const sizes = __ASSET_BYTES__
const fractions = new Map<string, number>()
let previous = 0

function update(path: string, loaded: number, complete: boolean) {
  const bar = document.querySelector<HTMLProgressElement>('#download')
  if (!bar || !bar.isConnected) return
  const size = sizes[path]
  fractions.set(path, complete ? 1 : size ? Math.min(0.999, loaded / size) : 0)
  // Five resources start in parallel. Only then is the first year's geometry known.
  const initial = [...fractions.keys()].filter((p) => !/^data\/borders\/\d/.test(p))
  if (initial.length !== 5) return
  const total = initial.reduce((n, p) => n + sizes[p], 0)
  const first = initial.reduce((n, p) => n + fractions.get(p)! * sizes[p], 0)
  const borders = [...fractions].find(([p]) => !initial.includes(p))?.[1] ?? 0
  const percent = Math.min(100, Math.floor((first * 85) / total + borders * 15))
  if (percent <= previous) return
  previous = bar.value = percent
  document.getElementById('percent')!.textContent = percent + '%'
}

export async function download(path: string) {
  update(path, 0, false)
  const prefix = path.startsWith('data/') ? __DATA_PREFIX__ : ''
  const response = await fetch(import.meta.env.BASE_URL + prefix + path)
  if (!response.ok) throw new Error(path + ' HTTP ' + response.status)
  if (previous === 100) return new Uint8Array(await response.arrayBuffer())
  if (!response.body) {
    const data = new Uint8Array(await response.arrayBuffer())
    update(path, data.length, true)
    return data
  }
  const reader = response.body.getReader()
  const chunks = []
  let length = 0
  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    chunks.push(value)
    length += value.byteLength
    update(path, length, false)
  }
  const data = new Uint8Array(length)
  let offset = 0
  for (const chunk of chunks) {
    data.set(chunk, offset)
    offset += chunk.length
  }
  update(path, length, true)
  return data
}
