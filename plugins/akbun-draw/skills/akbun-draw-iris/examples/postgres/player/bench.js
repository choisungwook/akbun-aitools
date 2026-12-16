import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { box, fold, group, mesh, pin, tube } from './materials.js'
import { ease, mix } from './math.js'

export const ink = {
  ivory: '#fff0d5',
  soft: '#dcc8b7',
  gold: '#ffd087',
  teal: '#93f2d7',
  red: '#ff978a',
  dark: '#23141a',
}
export const colors = {
  cream: [0xe3c8a4, ink.dark],
  white: [0xf6e4cf, ink.dark],
  muted: [0x3c3138, ink.soft],
  rose: [0x9b3d46, ink.ivory],
  berry: [0x51212b, ink.ivory],
  gold: [0xf1ba70, ink.dark],
  teal: [0x71ccaf, '#081d1c'],
  track: [0x2b2328, ink.ivory],
  dark: [0x171720, ink.ivory],
  reject: [0x452529, ink.red],
  green: [0x134943, ink.teal],
}
export function makePath(wire) {
  return (points, progress, key = 'gold') => {
    const n = points.length - 1
    for (let i = 0; i < n; i++) {
      const [x, y] = points[i],
        [u, v] = points[i + 1]
      const p = Math.min(1, Math.max(0, progress * n - i))
      wire(x, y, u, v, 'muted', 0.055, 0.044)
      if (p > 0) wire(x, y, mix(x, u, p), mix(y, v, p), key, 0.063, 0.077)
    }
  }
}
const unit = 60

function typeMap(message, color, size) {
  const canvas = document.createElement('canvas')
  const ctx = canvas.getContext('2d')
  const font = '600 ' + size + 'px IrisSans, sans-serif'
  ctx.font = font
  canvas.width = Math.ceil(ctx.measureText(message).width + 16)
  canvas.height = Math.ceil(size * 1.46)
  ctx.font = font
  ctx.fillStyle = color
  ctx.textBaseline = 'middle'
  ctx.textAlign = 'center'
  ctx.fillText(message, canvas.width / 2, canvas.height / 2 + size * 0.052)
  const map = new T.CanvasTexture(canvas)
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 4
  return map
}
function chassis(group, m) {
  const deck = new T.Group()
  group.add(deck)
  box(deck, m.oxblood, 0, 0, -0.34, 9.05, 5.5, 0.395, 0.18)
  box(deck, m.iron, 0, 0, -0.16, 8.93, 5.38, 0.17, 0.08)
  box(deck, m.gap, 0, 0, -0.096, 8.81, 5.24, 0.16, 0.076)
  for (const x of [-1, 1]) {
    for (const y of [-1, 1]) {
      box(deck, m.copper, x * 4.04, y * 2.687, -0.075, 0.62, 0.048, 0.071, 0.02)
      pin(deck, m, x * 4.276, y * 2.48, -0.01, 0.071)
    }
    for (let j = 0; j < 21; j++) {
      box(deck, j % 5 === 0 ? m.brass : m.copper, x * 4.516, (j - 10) * 0.21, -0.24, 0.154, 0.099, 0.25, 0.035)
    }
    for (let j = 0; j < 5; j++) {
      const k = x * (j * 0.109)
      tube(
        deck,
        j % 2 ? m.copper : m.brass,
        [
          [x * 0.26 + k, 3.82, -0.44],
          [x * 1 + k, 3.48, -0.53],
          [x * 2.78 + k, 3.13, -0.52],
          [x * 3.11 + k, 2.53, -0.37],
        ],
        0.035
      )
    }
  }
  fold(deck)
  return deck
}

// Drawing calls share a pool so seeking through a lesson never appends new scene nodes.
export function bench(parent, materials) {
  const root = group(parent),
    deck = chassis(root, materials)
  const items = [],
    shapes = new Map(),
    paints = new Map(),
    fonts = new Map()
  const plane = new T.PlaneGeometry(1, 1)
  let index = 0
  function piece(geometry, material, x, y, z, w, h, d) {
    let o = items[index]
    if (!o) {
      o = mesh(root, geometry, material)
      items.push(o)
    }
    o.geometry = geometry
    o.material = material
    o.position.set(x, y, z)
    o.scale.set(w, h, d)
    o.visible = true
    o.castShadow = geometry !== plane
    o.rotation.set(0, 0, 0)
    index++
    return o
  }
  function shape(w, h, d) {
    const k = [w, h, d].join('/')
    if (!shapes.has(k)) shapes.set(k, new RoundedBoxGeometry(w, h, d, 2, Math.min(0.067, h * 0.22, w * 0.22, d * 0.36)))
    return shapes.get(k)
  }
  function paint(key) {
    if (!paints.has(key)) {
      const color = colors[key][0]
      paints.set(
        key,
        new T.MeshStandardMaterial({
          color,
          roughness: 0.55,
          metalness: 0.09,
          emissive: color,
          emissiveIntensity: 0.21,
        })
      )
    }
    return paints.get(key)
  }
  function text(value, x, y, size = 0.32, color = 'ivory', z = 0.23, max = 8.3) {
    const message = String(value)
    const shade = ink[color] || color
    const k = message + '-' + shade
    if (!fonts.has(k)) {
      const map = typeMap(message, shade, unit)
      fonts.set(k, new T.MeshBasicMaterial({ map, transparent: true, toneMapped: false, depthWrite: false }))
    }
    const material = fonts.get(k)
    const texture = material.map.image
    const scale = Math.min(size / unit, max / texture.width)
    return piece(plane, material, x, y, z, texture.width * scale, texture.height * scale, 1)
  }
  function tile(value, x, y, w, h = 0.62, key = 'cream', z = 0.13, size = 0.3) {
    const depth = 0.215
    piece(shape(w, h, depth), paint(key), x, y, z, 1, 1, 1)
    if (value !== '') text(value, x, y, size, colors[key][1], z + depth / 2 + 0.014, w - 0.095)
  }
  function wire(x1, y1, x2, y2, key = 'muted', w = 0.041, z = 0.055) {
    const line = piece(
      shape(1, 0.08, 0.065),
      paint(key),
      (x1 + x2) / 2,
      (y1 + y2) / 2,
      z,
      Math.hypot(x1 - x2, y1 - y2),
      w / 0.08,
      1
    )
    line.rotation.z = Math.atan2(y2 - y1, x2 - x1)
  }
  const path = makePath(wire)
  const wheel = new T.CylinderGeometry(1, 1, 1, 24).rotateX(Math.PI / 2)
  const tire = new T.TorusGeometry(0.88, 0.12, 7, 28)
  function bearing(x, y, r, turn) {
    piece(wheel, materials.iron, x, y, 0.136, r, r, 0.19)
    piece(tire, materials.brass, x, y, 0.23, r, r, r)
    piece(wheel, materials.oxblood, x, y, 0.218, r * 0.699, r * 0.699, 0.078)
    for (let i = 0; i < 3; i++) {
      const a = turn + (i * Math.PI) / 3
      const o = piece(shape(1, 0.08, 0.065), materials.copper, x, y, 0.26, r * 1.39, r * 0.59, 0.48)
      o.rotation.z = a
    }
    piece(wheel, materials.ivory, x, y, 0.292, r * 0.188, r * 0.188, 0.079)
  }
  const tools = { text, tile, wire, path, bearing }
  return {
    root,
    render(action, progress, aperture) {
      index = 0
      deck.scale.y = 0.02 + 0.98 * ease(aperture, 0, 0.78)
      deck.scale.x = 0.23 + 0.77 * ease(aperture, 0, 0.63)
      if (aperture > 0.78) action(tools, progress)
      for (let i = index; i < items.length; i++) items[i].visible = false
    },
  }
}
