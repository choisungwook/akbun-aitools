import { group, box, disc, ring, oval, tube, pin, wheel, fold } from './materials.js'
import { TAU } from './math.js'

function board(g, m, w, h) {
  box(g, m.gap, 0, 0, -0.22, w + 0.06, h + 0.06, 0.66, 0.18)
  box(g, m.copper, 0, 0, 0.055, w, h, 0.21, 0.09)
  box(g, m.oxblood, 0, 0, 0.14, w - 0.04, h - 0.05, 0.18, 0.075)
  for (const s of [-1, 1]) {
    for (const q of [-1, 1]) pin(g, m, s * (w / 2 - 0.14), q * (h / 2 - 0.14), 0.23)
    for (let i = 0; i < 6; i++) box(g, m.brass, (i - 2.5) * 0.145, (s * h) / 2, -0.18, 0.06, 0.12, 0.42, 0.02)
  }
}

function terminal(g, m) {
  board(g, m, 1.91, 1.34)
  box(g, m.ceramic, 0, 0.08, 0.25, 1.73, 1.11, 0.36, 0.15)
  box(g, m.iron, 0, 0.08, 0.415, 1.49, 0.9, 0.1, 0.05)
  box(g, m.gap, 0, 0.08, 0.47, 1.36, 0.78, 0.07, 0.034)
  for (const j of [-1, 1])
    box(g, m.ivory, -0.4, j * 0.09 + 0.07, 0.519, 0.297, 0.055, 0.043, 0.02).rotation.z = -j * 0.64
  box(g, m.lamp, 0.14, -0.098, 0.52, 0.42, 0.053, 0.042, 0.015)
  for (let i = 0; i < 8; i++) box(g, m.brass, (i - 3.5) * 0.156, -0.55, 0.38, 0.11, 0.097, 0.24, 0.03)
  return (t) => (g.rotation.x = -0.086 * Math.sin(t))
}

function cutter(g, m) {
  board(g, m, 1.99, 1.12)
  const fingers = []
  for (let i = 0; i < 6; i++) {
    const part = group(g, (i - 2.5) * 0.244, 0, 0.21)
    box(part, i % 2 ? m.lacquer : m.silk, 0, 0, 0.155, 0.229, 1.16, 0.52, 0.111)
    for (const y of [-0.39, 0.39]) box(part, m.brass, 0, y, 0.17, 0.24, 0.043, 0.55, 0.021)
    box(part, m.oxblood, 0, 0.03, 0.414, 0.07, 0.41, 0.034, 0.016)
    fold(part)
    fingers.push(part)
  }
  for (const s of [-1, 1]) {
    box(g, m.ivory, s * 0.895, 0, 0.26, 0.18, 0.82, 0.54, 0.085)
    box(g, m.brass, 0, s * 0.585, 0.13, 1.57, 0.075, 0.18, 0.03)
  }
  return (t) => fingers.forEach((p, i) => (p.position.y = 0.19 * Math.sin(t * 4 - i * 1.2)))
}

function archive(g, m) {
  const leaves = []
  board(g, m, 1.69, 1.56)
  for (let i = 0; i < 5; i++) {
    const y = (i - 2) * 0.263,
      l = group(g, 0, y, 0)
    box(l, m.claret, 0, 0, 0.21, 1.34, 0.23, 0.79, 0.07)
    box(l, i % 2 ? m.ivory : m.ceramic, 0, 0, 0.59, 1.32, 0.172, 0.08, 0.035)
    box(l, m.brass, -0.36, 0, 0.654, 0.36, 0.063, 0.071, 0.02)
    disc(l, i === 2 ? m.lamp : m.copper, 0.49, 0, 0.66, 0.041, 0.032)
    fold(l)
    leaves.push(l)
  }
  return (t) => leaves.forEach((l, i) => (l.position.z = 0.35 * Math.pow(0.5 + 0.5 * Math.cos(i * 1.32 - t * 3), 7)))
}

function forks(g, m) {
  const ends = []
  for (let i = 0; i < 3; i++) {
    const x = (i - 1) * 0.665
    const pod = group(g, x, -0.377, 0)
    oval(pod, m.lacquer, 0, -0.05, 0, 0.39, 0.51, 0.466)
    disc(pod, m.claret, 0, -0.02, 0.325, 0.295, 0.17)
    ring(pod, m.brass, 0, -0.02, 0.43, 0.24, 0.028)
    for (let k = 0; k < 6; k++) {
      const a = (TAU * k) / 6
      disc(pod, m.oxblood, 0.151 * Math.cos(a), 0.151 * Math.sin(a), 0.433, 0.056, 0.034)
    }
    pin(pod, m, 0, 0, 0.447, 0.065)
    fold(pod)
    ends.push(pod)
    tube(
      g,
      m.oxblood,
      [
        [0, 0.55, -0.18],
        [x * 0.43, 0.17, -0.16],
        [x, 0.018, -0.1],
        [x, -0.225, 0],
      ],
      0.133
    )
    tube(
      g,
      m.brass,
      [
        [0, 0.55, 0.09],
        [x * 0.52, 0.2, 0.08],
        [x, 0.085, 0.12],
        [x, -0.31, 0.21],
      ],
      0.045
    )
  }
  disc(g, m.ceramic, 0, 0.59, -0.06, 0.462, 0.73)
  ring(g, m.copper, 0, 0.59, 0.315, 0.37, 0.036)
  const gear = wheel(g, m, 0, 0.59, 0.372, 0.274, 16)
  return (t) => {
    gear.rotation.z = t * 1.6
    ends.forEach((p, i) => (p.position.z = 0.135 * (0.5 + 0.5 * Math.cos((i * TAU) / 3 - t * 3))))
  }
}

function mill(g, m) {
  disc(g, m.oxblood, 0, 0, -0.095, 1.0, 0.9)
  for (const z of [-0.41, -0.18, 0.05, 0.28]) ring(g, m.copper, 0, 0, z, 1.006, 0.023)
  ring(g, m.ivory, 0, 0, 0.326, 0.931, 0.091)
  disc(g, m.graphite, 0, 0, 0.347, 0.856, 0.096)
  const rotor = group(g, 0, 0, 0.446)
  for (let i = 0; i < 17; i++) {
    const a = (TAU * i) / 17
    const petal = box(
      rotor,
      i % 2 ? m.lacquer : m.silk,
      0.53 * Math.cos(a),
      0.53 * Math.sin(a),
      0.04,
      0.566,
      0.154,
      0.247,
      0.073
    )
    petal.rotation.set(0.29, 0, a + 0.32, 'ZXY')
    pin(g, m, 1.08 * Math.cos(a), 1.08 * Math.sin(a), 0.31, 0.039)
    box(g, m.iron, 1.015 * Math.cos(a), 1.015 * Math.sin(a), 0.03, 0.24, 0.132, 0.552, 0.04).rotation.z = a
  }
  fold(rotor)
  const core = wheel(g, m, 0, 0, 0.63, 0.31, 18)
  return (t) => {
    rotor.rotation.z = t * 0.86
    core.rotation.z = -t * 1.44
  }
}

function memory(g, m) {
  const banks = []
  board(g, m, 2.23, 1.42)
  for (let i = 0; i < 4; i++) {
    const chip = group(g, (i - 1.5) * 0.443, 0, 0.29)
    box(chip, m.lacquer, 0, 0, 0, 0.408, 1.06, 0.41, 0.092)
    for (let k = 0; k < 9; k++) {
      box(chip, k === 6 ? m.brass : m.claret, 0, (k - 4) * 0.096, 0.201, 0.41, 0.052, 0.12, 0.025)
    }
    for (const sign of [-1, 1]) {
      box(chip, m.ceramic, 0, sign * 0.53, 0.056, 0.404, 0.16, 0.36, 0.072)
      for (let j = -1; j <= 1; j++) box(chip, m.brass, j * 0.105, sign * 0.62, 0.046, 0.051, 0.155, 0.13, 0.02)
    }
    fold(chip)
    banks.push(chip)
  }
  return (t) =>
    banks.forEach((o, i) => (o.position.z = 0.29 + 0.29 * Math.pow(0.5 + 0.5 * Math.cos(t * 4 - i * 1.6), 6)))
}

function fileStack(g, m) {
  const pages = []
  for (let j = 0; j < 7; j++) {
    const l = group(g, 0, (j - 3) * 0.219, 0)
    box(l, m.graphite, 0, 0, 0, 1.855, 0.198, 1.17, 0.09)
    box(l, j === 6 ? m.ceramic : m.lacquer, 0, 0.044, 0.063, 1.908, 0.128, 1.16, 0.063)
    for (let i = 0; i < 6; i++) box(l, m.brass, -0.744 + i * 0.105, 0, 0.64, 0.072, 0.056, 0.087, 0.022)
    fold(l)
    pages.push(l)
  }
  for (const s of [-1, 1]) box(g, m.copper, s * 0.97, 0, -0.21, 0.055, 1.62, 0.41, 0.027)
  return (t) => pages.forEach((p, i) => (p.position.z = 0.21 * Math.pow(0.5 + 0.5 * Math.cos(2.7 * t + i), 6)))
}

function register(g, m) {
  board(g, m, 2.06, 1.31)
  const reels = []
  for (const x of [-0.49, 0.49]) {
    disc(g, m.copper, x, 0.045, 0.265, 0.481, 0.15)
    disc(g, m.claret, x, 0.045, 0.418, 0.412, 0.17)
    reels.push(wheel(g, m, x, 0.045, 0.51, 0.392, 16))
  }
  for (const s of [-1, 1]) box(g, m.brass, 0, s * 0.448 + 0.045, 0.39, 0.999, 0.036, 0.15, 0.017)
  return (t) => reels.forEach((r) => (r.rotation.z = -t * 1.83))
}

function loom(g, m) {
  board(g, m, 1.97, 1.38)
  for (let i = 0; i < 3; i++) {
    const x = (i - 1) * 0.48
    box(g, m.oxblood, x, 0, 0.336, 0.35, 1.13, 0.4, 0.155)
    for (const y of [-0.43, 0.43]) box(g, m.ivory, x, y, 0.38, 0.38, 0.18, 0.49, 0.067)
  }
  const gear = wheel(g, m, -0.38, -0.005, 0.606, 0.382, 18)
  const gear2 = wheel(g, m, 0.398, -0.005, 0.606, 0.357, 16)
  return (t) => {
    gear.rotation.z = t
    gear2.rotation.z = (-t * 18) / 16
  }
}

function governor(g, m) {
  disc(g, m.oxblood, 0, 0, -0.055, 0.878, 0.96)
  ring(g, m.brass, 0, 0, 0.464, 0.768, 0.051)
  disc(g, m.ceramic, 0, 0, 0.443, 0.727, 0.24)
  for (let i = 0; i < 17; i++) {
    const a = (i * Math.PI) / 12 - Math.PI / 6
    box(g, m.oxblood, 0.577 * Math.cos(a), 0.577 * Math.sin(a), 0.567, 0.12, 0.04, 0.028, 0.012).rotation.z = a
  }
  const lever = group(g, 0, 0, 0.6)
  box(lever, m.lacquer, 0.167, 0, 0, 0.824, 0.093, 0.059, 0.025)
  disc(lever, m.copper, 0, 0, 0.015, 0.132, 0.153)
  pin(lever, m, 0, 0, 0.11, 0.077)
  fold(lever)
  return (t) => (lever.rotation.z = Math.PI * 0.5 + 1.41 * Math.sin(t * 2.4))
}

const forms = { governor, terminal, cutter, archive, forks, mill, memory, fileStack, register, loom }
export function component(root, m, kind) {
  const base = group(root)
  const machine = group(base)
  const animate = forms[kind](machine, m)
  fold(machine)
  return { base, drive: animate }
}
