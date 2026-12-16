import { group, box, disc, tube, pin, fold } from './materials.js'
import { TAU, ease } from './math.js'

function seal(g, m) {
  for (const y of [-0.28, 0, 0.28]) {
    const pts = Array.from({ length: 21 }, (_, i) => {
      const a = (Math.PI * i) / 20
      return [0.55 * Math.cos(a), y - 0.16 * Math.sin(a), 0.017]
    })
    if (y > 0)
      for (let i = 1; i <= 20; i++) {
        const a = Math.PI * (1 + i / 20)
        pts.push([0.55 * Math.cos(a), y - 0.16 * Math.sin(a), 0.017])
      }
    tube(g, m.oxblood, pts, 0.033, 48)
  }
  for (const x of [-0.55, 0.55]) box(g, m.oxblood, x, 0, 0.017, 0.065, 0.56, 0.062, 0.02)
}

function grille(g, m, w) {
  for (let i = 0; i < 11; i++) {
    const x = ((i - 5) * w) / 12
    box(g, m.inset, x, 0, 0.001, 0.061, 0.32, 0.024, 0.012)
    box(g, m.gap, x, 0.008, 0.014, 0.041, 0.27, 0.015, 0.007)
  }
}

export function enclosure(scene, m, emblem) {
  const hull = group(scene),
    segments = []
  function part(pos, shift, spin, delay) {
    const item = group(hull, ...pos)
    segments.push({ item, pos, shift, spin, delay })
    return item
  }
  const face = part([-0.53, 0.13, 1.82], [-5.65, 2.35, 2.03], [-0.32, -1.45, 0.23], 0.46)
  box(face, m.ceramic, 0, 0, 0, 2.99, 5.2, 0.43, 0.2)
  box(face, m.inset, 0, 0, -0.22, 2.73, 5.01, 0.12, 0.05)
  box(face, m.claret, 0, 0, -0.31, 2.57, 4.86, 0.09, 0.045)
  for (const x of [-1, 1]) {
    for (const y of [-2.32, 2.32]) pin(face, m, x * 1.21, y, 0.218, 0.061)
    for (let i = 0; i < 12; i++) box(face, m.copper, x * 0.86, -2.1 + i * 0.36, -0.388, 0.6, 0.074, 0.07, 0.013)
  }
  if (emblem === 'database') seal(group(face, 0, 0.65, 0.214), m)
  else for (const y of [0.27, 0.69, 1.11]) box(face, m.oxblood, 0, y, 0.214, 0.94, 0.097, 0.068, 0.034)
  grille(group(face, 0, -1.61, 0.215), m, 2.18)
  for (const y of [-0.12, -0.21]) box(face, m.inset, 0, y, 0.213, 0.86, 0.023, 0.012, 0)
  fold(face)
  const spine = part([1.48, 0.14, 1.82], [6.5, -1.1, 2.12], [0.49, 1.43, -0.55], 0.25)
  box(spine, m.ceramic, 0, 0, 0, 0.935, 5.16, 0.43, 0.18)
  box(spine, m.iron, 0, 0.35, 0.221, 0.51, 3.09, 0.013, 0.006)
  for (let i = 0; i < 12; i++) {
    const y = 1.72 - i * 0.25
    box(spine, m.oxblood, 0, y, 0.248, 0.47, 0.16, 0.077, 0.035)
    box(spine, i % 3 === 0 ? m.brass : m.lacquer, 0, y, 0.29, 0.335, 0.085, 0.027, 0.013)
  }
  for (let i = 0; i < 3; i++) disc(spine, i === 0 ? m.lamp : m.copper, 0, -1.57 - i * 0.2, 0.226, 0.052, 0.031)
  fold(spine)
  for (const s of [-1, 1]) {
    const cheek = part(
      [s * 2.115, 0.13, 0],
      [s * 6.9, 1.6, -1.29],
      [s * 0.47, s * 1.35, s * 0.24],
      s === 1 ? 0.14 : 0.6
    )
    box(cheek, m.ceramic, 0, 0, 0, 0.405, 5.18, 3.82, 0.19)
    box(cheek, m.inset, -s * 0.237, 0, 0, 0.1, 4.93, 3.45, 0.048)
    const vent = group(cheek, s * 0.206, 0.39, -0.3)
    vent.rotation.y = (s * Math.PI) / 2
    for (const y of [-1.66, -1.07, -0.48, 0.11, 0.7, 1.29]) {
      const panel = group(vent, 0, y, 0)
      grille(panel, m, 2.05)
      fold(panel)
    }
    for (const x of [-1.62, 1.62])
      tube(
        cheek,
        m.brass,
        [
          [s * 0.212, -2.1, x],
          [s * 0.212, 0, x],
          [s * 0.212, 2.1, x],
        ],
        0.015
      )
    fold(cheek)
    const cap = part([0, s * 2.84 + 0.13, 0], [s * 1.8, s * 6.6, -1.55], [s * 1.13, 0.28, s * 0.61], s === 1 ? 0 : 1.65)
    box(cap, m.ceramic, 0, 0, 0, 4.63, 0.355, 4.05, 0.175)
    box(cap, m.iron, 0, -s * 0.2, 0, 4.28, 0.12, 3.74, 0.05)
    box(cap, m.brass, 0, -s * 0.25, 0, 4.18, 0.1, 3.64, 0.047)
    box(cap, m.oxblood, 0, -s * 0.34, 0, 3.76, 0.2, 3.25, 0.098)
    for (let i = 0; i < 9; i++) box(cap, m.inset, (i - 4) * 0.354, s * 0.18, 0, 0.063, 0.01, 2.3, 0.004)
    for (let j = 0; j < 5; j++) box(cap, m.lacquer, (j - 2) * 0.57, -s * 0.49, 0, 0.39, 0.31, 2.75, 0.14)
    fold(cap)
    for (const z of [-1.56, 1.54]) {
      const key = part(
        [s * 1.79, 0.08, z],
        [s * 4.25, -6.4, z * 2.05],
        [0.8 * s, 0.65 * z, -s * 0.93],
        1.43 + (z + 1.56) * 0.26
      )
      box(key, m.brass, 0, 0, 0, 0.17, 5.22, 0.17, 0.072)
      for (let i = 0; i < 5; i++) box(key, m.ceramic, 0, (i - 2) * 1.13, 0, 0.28, 0.74, 0.28, 0.12)
      fold(key)
    }
    const ribs = part([s * 1.31, 0, -1.55], [s * 5.3, -1.4, -4.9], [0.2, s * 1.35, s * 0.65], 1.82)
    for (let j = 0; j < 6; j++) {
      const y = (j - 2.5) * 0.78
      tube(
        ribs,
        m.inset,
        [
          [0, y, -0.13],
          [s * 0.52, y, 0.12],
          [s * 0.63, y, 1.35],
          [s * 0.57, y, 2.84],
        ],
        0.102
      )
      tube(
        ribs,
        m.brass,
        [
          [0, y - 0.12, -0.12],
          [s * 0.55, y - 0.12, 0.18],
          [s * 0.61, y - 0.12, 1.31],
          [s * 0.55, y - 0.12, 2.92],
        ],
        0.023
      )
    }
    box(ribs, m.iron, 0, 0, -0.16, 0.24, 4.46, 0.24, 0.11)
    fold(ribs)
  }
  const base = part([0, -3.22, -0.12], [-1, -7.3, 0.6], [0.23, 1, 0.15], 2.36)
  box(base, m.graphite, 0, 0.026, 0, 4.17, 0.39, 3.63, 0.18)
  for (let i = 0; i < 4; i++) {
    const x = (i - 1.5) * 0.78
    disc(base, m.copper, x, 0, 1.83, 0.145, 0.06)
    disc(base, m.gap, x, 0, 1.88, 0.087, 0.04)
    for (let n = 0; n < 4; n++) {
      const k = (n - 1.5) * 0.069
      tube(
        base,
        n % 2 ? m.copper : m.brass,
        [
          [x + k, -0.08, 1.89],
          [x + k, -0.36, 2.09],
          [x * 0.72 + k, -1.13, 1.46],
          [x * 1.85 + k, -2.3, 1.96],
          [x * 2 + k, -4.4, 1.15],
        ],
        0.026
      )
    }
  }
  fold(base)
  const back = part([0, 0.1, -1.94], [0, 2.6, -7.7], [-1.48, -0.23, 0.26], 2.1)
  box(back, m.ceramic, 0, 0, 0, 4.14, 5.17, 0.25, 0.12)
  box(back, m.oxblood, 0, 0, 0.18, 3.94, 4.87, 0.16, 0.08)
  for (let j = 0; j < 10; j++) box(back, m.copper, (j - 4.5) * 0.36, 0, 0.31, 0.095, 4.46, 0.055, 0.02)
  fold(back)
  for (let i = 0; i < 8; i++) {
    const a = (i * TAU) / 8,
      x = 1.92 * Math.sign(Math.cos(a) || 1),
      y = ((i % 4) - 1.5) * 1.44
    const bolt = part(
      [x, y, 1.69],
      [6.25 * Math.cos(a), 6.75 * Math.sin(a), 6],
      [0.8 * i, 0.31 * i, 0.93 * i],
      0.17 * i
    )
    disc(bolt, m.iron, 0, 0, 0, 0.071, 0.52)
    disc(bolt, m.brass, 0, 0, 0.26, 0.114, 0.088)
    for (let n = 0; n < 5; n++) disc(bolt, m.brass, 0, 0, -0.23 + n * 0.048, 0.081, 0.017)
    fold(bolt)
  }
  return (t) => {
    hull.visible = t < 6.2
    if (!hull.visible) return
    for (const { item, pos, shift, spin, delay } of segments) {
      const time = t - delay
      const k = 0.46 * ease(time, 0.38, 2.47) + 1.17 * ease(time, 2.15, 3.84)
      item.position.set(...pos.map((v, i) => v + shift[i] * k))
      item.rotation.set(...spin.map((v) => v * (0.31 * ease(time, 0.72, 2.32) + 0.78 * ease(time, 1.88, 4.12))))
      item.scale.setScalar(1 - 0.999 * ease(time, 3.14, 3.82))
      item.visible = time < 3.82
    }
  }
}
