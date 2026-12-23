import { download } from './download'
import source from './earth.frag?raw'
import { colorOf, type Border } from './model'

export interface View {
  width: number
  height: number
  x: number
  y: number
  radius: number
  lon: number
  lat: number
  ratio: number
  political: boolean
  grid: boolean
}
export const rad = Math.PI / 180
export function canvas(w: number, h: number) {
  const c = document.createElement('canvas')
  c.width = w
  c.height = h
  return c
}

function gpu(gl: WebGL2RenderingContext, image: ImageBitmap) {
  const program = gl.createProgram()!
  function shader(type: number, body: string) {
    const s = gl.createShader(type)!
    gl.shaderSource(s, body)
    gl.compileShader(s)
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)!)
    gl.attachShader(program, s)
  }
  shader(
    gl.VERTEX_SHADER,
    `#version 300 es
    void main(){
      vec2 pos=vec2(gl_VertexID==1 ? 3.0 : -1.0,gl_VertexID==2 ? 3.0 : -1.0);
      gl_Position=vec4(pos,0.,1.);
    }`,
  )
  shader(gl.FRAGMENT_SHADER, source)
  gl.linkProgram(program)
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program)!)
  gl.useProgram(program)
  const uniform = (name: string) => gl.getUniformLocation(program, name)
  for (const [i, name] of ['terrain', 'regions'].entries()) {
    gl.activeTexture(gl.TEXTURE0 + i)
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture())
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR)
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR)
    gl.uniform1i(uniform(name), i)
    if (!i) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image)
      gl.generateMipmap(gl.TEXTURE_2D)
    }
  }
  const camera = uniform('viewport'),
    rotation = uniform('rotation')
  const regions = uniform('political'),
    grid = uniform('grid')
  return {
    update(c: HTMLCanvasElement) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c)
      gl.generateMipmap(gl.TEXTURE_2D)
    },
    draw(v: View) {
      gl.viewport(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight)
      gl.uniform4f(camera, v.x * v.ratio, (v.height - v.y) * v.ratio, v.radius * v.ratio, v.ratio)
      gl.uniform2f(rotation, v.lon * rad, v.lat * rad)
      gl.uniform1i(regions, +v.political)
      gl.uniform1i(grid, +v.grid)
      gl.clear(gl.COLOR_BUFFER_BIT)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    },
  }
}

// A CPU implementation of the same sphere for browsers without WebGL 2.
function software(context: CanvasRenderingContext2D, image: ImageBitmap, width: number) {
  const h = width / 2
  const c = canvas(width, h).getContext('2d', { willReadFrequently: true })!
  c.drawImage(image, 0, 0, width, h)
  const base = c.getImageData(0, 0, width, h).data
  let mask: Uint8ClampedArray
  return {
    update(map: HTMLCanvasElement) {
      mask = map.getContext('2d')!.getImageData(0, 0, width, h).data
    },
    draw(v: View) {
      const x0 = Math.floor(Math.max(0, v.x - v.radius)),
        y0 = Math.floor(Math.max(0, v.y - v.radius))
      const w = Math.ceil(Math.min(v.width, v.x + v.radius) - x0),
        h = Math.ceil(Math.min(v.height, v.y + v.radius) - y0)
      const frame = context.createImageData(w, h)
      const s = Math.sin(v.lat * rad),
        c = Math.cos(v.lat * rad)
      for (let j = 0; j < h; j++)
        for (let i = 0; i < w; i++) {
          const x = (i + x0 - v.x) / v.radius,
            y = (v.y - j - y0) / v.radius
          const zz = 1 - x * x - y * y
          if (zz < 0) continue
          const z = Math.sqrt(zz)
          const u = Math.atan2(x, c * z - s * y) / rad + v.lon + 540
          const t = 90 - Math.asin(c * y + s * z) / rad
          const k = 4 * ((Math.floor((u * width) / 360) % width) + Math.floor((t * width) / 360) * width)
          const a = v.political ? (mask[k + 3] / 255) * (base[k] > base[k + 2] ? 0.94 : 0.4) : 0
          const lum = base[k + 1] / 255
          const grid =
            v.grid &&
            Math.min(Math.abs(((u + 7.5) % 15) - 7.5), Math.abs(((t + 7.5) % 15) - 7.5)) < 25 / v.radius
          const off = 4 * (i + w * j)
          for (let channel = 0; channel < 3; channel++) {
            const tint = mask[k + channel] * (0.48 + 0.8 * lum) + (lum - 0.59) * 110
            const clr = base[k + channel] * (1 - a) + tint * a
            frame.data[off + channel] =
              clr * (0.73 + 0.36 * (-0.35 * x + 0.52 * y + 0.89 * z)) +
              (50 + channel * 65) * (1 - z) ** 4 +
              (grid ? 18 : 0)
          }
          frame.data[off + 3] = 255
        }
      context.clearRect(0, 0, v.width, v.height)
      context.putImageData(frame, x0, y0)
    },
  }
}

export async function renderer(target: HTMLCanvasElement) {
  const gl = target.getContext('webgl2', { alpha: true, premultipliedAlpha: false, antialias: false })
  const maxTexture = gl?.getParameter(gl.MAX_TEXTURE_SIZE) ?? 2048
  const texWidth = Math.min(4096, maxTexture)
  const key = maxTexture < 6144 || innerWidth < 560 ? 'world-small' : 'world'
  const data = await download('maps/' + key + '.webp')
  const image = await createImageBitmap(new Blob([data], { type: 'image/webp' }))
  const map = canvas(texWidth, texWidth / 2)
  const ctx = map.getContext('2d')!
  const scale = texWidth / 360
  const backend = gl ? gpu(gl, image) : software(target.getContext('2d')!, image, texWidth)
  image.close()
  return {
    accelerated: !!gl,
    update(rows: Border[]) {
      ctx.setTransform(scale, 0, 0, -scale, texWidth / 2, texWidth / 4)
      ctx.clearRect(-180, -90, 360, 180)
      for (const entry of rows) {
        ctx.fillStyle = colorOf(entry.name)
        for (const polygon of entry.coordinates) {
          ctx.beginPath()
          for (const ring of polygon) {
            ctx.moveTo(ring[0][0], ring[0][1])
            for (let j = 1; j < ring.length; j++) ctx.lineTo(ring[j][0], ring[j][1])
            ctx.closePath()
          }
          ctx.fill('evenodd')
        }
      }
      backend.update(map)
    },
    draw: backend.draw,
  }
}
