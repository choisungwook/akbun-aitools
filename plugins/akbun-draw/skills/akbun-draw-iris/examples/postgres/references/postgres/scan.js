import { ease, mix, clamp, phase } from '../../player/math.js'
import sample from './measurements.json' with { type: 'json' }

const rows = sample.orders
const flat = (item, cols) => cols.map((k) => item[k]).join('     ')

export function parse({ text, tile, path, bearing }, p) {
  const words = ['SELECT', 'id,', 'qty', 'FROM', 'orders']
  const u = ease(p, 0.08, 0.44)
  const v = ease(p, 0.496, 0.811)
  for (const side of [-1, 1]) {
    bearing(3.611 * side, 0.47, 0.365, side * 4.2 * p)
    path(
      [
        [0, 0.96],
        [0, 0.314],
        [side * 2.09, 0.314],
        [side * 2.09, 0.06],
      ],
      phase(p, 0.29, 0.64)
    )
    if (p > 0.52) text(side < 0 ? '출력할 열' : '읽을 테이블', side * 2.09, -0.33, 0.36, 'soft')
  }
  const target = [
    [-0.01, 1.17],
    [-2.66, -1.14],
    [-1.42, -1.14],
    [2.09, -1.14],
    [2.09, -1.99],
  ]
  const x = [-2.67, -1.02, 0.05, 1.32, 2.87]
  words.forEach((s, i) => {
    const [a, b] = target[i],
      y = mix(1.84, b, ease(p, 0.33 + i * 0.035, 0.66 + i * 0.057))
    const isKey = i === 0 || i === 3
    const w = [1.85, 1.02, 1.01, 1.35, 1.89][i]
    tile(s, mix(x[i] * (0.88 + 0.12 * u), a, v), y, w, 0.65, isKey ? 'gold' : 'cream', 0.19 + 0.25 * (i % 2), 0.36)
  })
  if (p > 0.81) text('구문 트리', -2.36, 1.22, 0.4, 'gold')
}

export function resolveNames({ text, tile, path }, p) {
  const cols = ['id', 'drink_id', 'qty']
  text('시스템 카탈로그', 0, 2.02, 0.38, 'gold')
  tile('orders', 0, 1.25, 2.02, 0.65, 'cream', 0.17, 0.39)
  cols.forEach((c, i) => {
    const x = (i - 1) * 2.62
    path(
      [
        [0, 0.99],
        [0, 0.64],
        [x, 0.64],
        [x, 0.21],
      ],
      phase(p, 0, 0.36)
    )
    tile(c, x, 0.06, 2.17, 0.64, p > 0.43 && i !== 1 ? 'teal' : 'muted', 0.17, 0.38)
    if (p > 0.24) text('integer', x, -0.58, 0.33, 'soft')
    if (i !== 1 && p > 0.41) {
      const q = ease(p, 0.41, 0.79)
      tile(c, mix(x, (i - 1) * 0.82, q), mix(0.06, -1.36, q), 1.42, 0.57, 'teal', 0.49, 0.36)
    }
  })
  if (p > 0.77) text('재작성할 규칙 없음', 0, -2.09, 0.37, 'ivory')
}

export function plan({ text, tile, path }, p) {
  const estimate = sample.plans.select
  text('orders', 0, 2.06, 0.46, 'ivory')
  for (let i = 0; i < 6; i++) {
    const x = (i - 2.5) * 1.12
    tile(i + 1, x, 1.31, 0.95, 0.59, p > (i + 1) * 0.058 ? 'gold' : 'muted', 0.14, 0.4)
  }
  path(
    [
      [0, 0.95],
      [0, -0.65],
    ],
    phase(p, 0.29, 0.56)
  )
  tile('1페이지   ·   ' + estimate['Plan Rows'] + '행', 0, 0.16, 4.08, 0.73, 'berry', 0.17, 0.42)
  if (p > 0.42) {
    const k = ease(p, 0.42, 0.76)
    tile('Seq Scan', 0, mix(0.21, -1.16, k), 3.47, 0.81, 'teal', 0.46, 0.55)
    if (p > 0.7) text('추정 비용  ' + estimate['Total Cost'].toFixed(2), 0, -2.02, 0.37, 'soft')
  }
}

export function pull({ text, tile, path, bearing }, p) {
  const t = p * 6,
    i = Math.min(5, Math.floor(t)),
    f = t - i
  text('상위 노드', -2.94, 1.91, 0.385, 'gold')
  text('Seq Scan', 2.94, 1.91, 0.385, 'gold')
  tile('실행기', -2.94, 0.81, 2.08, 1.02, 'berry', 0.16, 0.47)
  tile('주문 테이블', 2.94, 0.81, 2.25, 1.02, 'berry', 0.16, 0.39)
  path(
    [
      [-1.93, 1.13],
      [1.93, 1.13],
    ],
    phase(f, 0, 0.4)
  )
  path(
    [
      [1.93, 0.49],
      [-1.93, 0.49],
    ],
    phase(f, 0.39, 0.82),
    'teal'
  )
  if (f < 0.41) tile('다음 행', mix(-1.35, 1.35, ease(f, 0, 0.39)), 1.13, 1.51, 0.53, 'gold', 0.41, 0.32)
  else tile('행 ' + (i + 1), mix(1.43, -1.43, ease(f, 0.41, 0.83)), 0.49, 1.1, 0.53, 'teal', 0.4, 0.335)
  bearing(-2.926, -0.176, 0.264, -t * 2)
  bearing(2.926, -0.176, 0.264, t * 2)
  text('id', -3.91, -1.23, 0.34, 'soft')
  text('수량', -3.84, -1.94, 0.32, 'soft')
  rows.forEach((r, j) => {
    const x = (j - 2.5) * 1.16 + 0.33
    tile(r.id, x, -1.23, 0.99, 0.57, j < i || (j === i && f > 0.81) ? 'teal' : 'muted', 0.13, 0.375)
    tile(r.qty, x, -1.94, 0.99, 0.57, j < i || (j === i && f > 0.81) ? 'cream' : 'muted', 0.13, 0.375)
  })
}

export function project({ text, tile, wire }, p) {
  const input = [-2.72, 0, 2.72]
  const selected = [-1.42, 0, 1.42]
  const fields = ['id', 'drink_id', 'qty']
  const k = ease(p, 0.5, 0.895)
  input.forEach((x, j) => {
    const out = j !== 1
    const dx = out ? mix(x, selected[j], k) : 0
    if (!out && p > 0.75) return
    text(fields[j], dx, 2, 0.409, out ? 'gold' : 'soft')
    rows.forEach((r, i) => {
      const y = 1.31 - i * 0.632
      const offset = out ? y : y - 3.58 * ease(p, 0.025, 0.669)
      if (offset < -2.06) return
      tile(r[fields[j]], dx, offset, 2.34, 0.54, out ? (p > 0.5 ? 'teal' : 'cream') : 'muted', out ? 0.445 : 0.12, 0.38)
    })
  })
  if (p > 0.63) {
    for (const sign of [-1, 1]) wire(sign * 2.91, -2.04, sign * 2.91, 1.7, 'gold', 0.043)
  }
}

export function filter({ text, tile, wire, path, bearing }, p, minimum = 3) {
  const count = rows.length,
    step = p * count
  const i = clamp(Math.floor(step), 0, count - 1),
    f = step - i
  const r = rows[i],
    pass = r.qty >= minimum
  const seen = rows.slice(0, i + (f > 0.81 ? 1 : 0))
  const yes = seen.filter((t) => t.qty >= minimum)
  const no = seen.length - yes.length
  text('id     수량', -3, 2.08, 0.36, 'soft')
  text('통과  ' + yes.length, 3, 2.08, 0.365, 'teal')
  tile('qty ≥ ' + minimum, 0, 1.18, 2.42, 0.755, 'gold', 0.16, 0.448)
  const open = ease(f, 0.34, 0.55) * (1 - ease(f, 0.82, 1))
  for (const sign of [-1, 1]) {
    const pivotX = sign * 1.31
    const pivotY = 0.636
    const angle = sign === -1 ? ease(f, 0.04, 0.27) * (1 - ease(f, 0.31, 0.55)) : pass ? open : 0
    const swing = angle * Math.PI * 0.46
    wire(
      pivotX,
      pivotY,
      pivotX + sign * 1.106 * Math.sin(swing),
      pivotY - 1.106 * Math.cos(swing),
      'gold',
      0.132,
      0.167
    )
    bearing(pivotX, pivotY, 0.23, sign * swing)
    const lift = pass ? 0 : open
    wire(sign * 0.895, -0.667, sign * (0.06 + 0.835 * lift), -0.667 - lift * 0.734, 'rose', 0.119, 0.15)
    bearing(sign * 0.895, -0.667, 0.159, -sign * lift)
  }
  path(
    [
      [-2.7, 0],
      [0, 0],
      [2.61, 0],
    ],
    pass ? phase(f, 0, 0.83) : 0.5 * phase(f, 0, 0.35),
    pass ? 'teal' : 'gold'
  )
  path(
    [
      [0, -0.17],
      [0, -1.52],
    ],
    pass ? 0 : phase(f, 0.55, 0.86),
    'rose'
  )
  text('제외  ' + no, 0, -2.02, 0.385, 'red')
  rows.forEach((v, j) => {
    if (j <= i) return
    tile(flat(v, ['id', 'qty']), -3, 1.44 - j * 0.588, 1.89, 0.5, 'muted', 0.18, 0.35)
  })
  yes.forEach((v, j) => tile(flat(v, ['id', 'qty']), 3, 1.41 - j * 0.59, 1.89, 0.52, 'teal', 0.18, 0.355))
  if (f <= 0.81) {
    const a = ease(f, 0, 0.33),
      b = ease(f, 0.54, 0.82)
    const x = -3 * (1 - a) + (pass ? 3 * b : 0)
    const y = (1.44 - i * 0.588) * (1 - a) + (pass ? 1.41 - yes.length * 0.59 : -1.34) * b
    tile(flat(r, ['id', 'qty']), x, y, 1.89, 0.575, f < 0.32 ? 'cream' : pass ? 'teal' : 'rose', 0.66, 0.38)
  }
  if (f > 0.32) text(r.qty + (pass ? ' ≥ ' : ' < ') + minimum, pass ? 3 : -2.92, -2.07, 0.385, pass ? 'teal' : 'red')
}

export function compare({ text, tile, wire }, p) {
  const costs = [sample.comparison.cost, sample.plans.index['Total Cost']]
  text('조회 대상   1 / 4,096행', 0, 1.99, 0.465, 'ivory')
  costs.forEach((n, i) => {
    const y = 1 - i * 1.3
    const k = ease(p, 0.06 + i * 0.17, 0.57 + i * 0.17)
    const w = (n / costs[0]) * 6.71 * k
    text(i ? 'Index Scan' : 'Seq Scan', -2.49, y, 0.39, i ? 'teal' : 'soft')
    text(n.toFixed(2), 3.25, y, 0.395, 'gold')
    wire(-3.56, y - 0.5, 3.56, y - 0.5, 'muted', 0.24)
    if (w > 0) wire(-3.56, y - 0.5, -3.56 + w, y - 0.5, i ? 'teal' : 'rose', 0.275, 0.14)
  })
  if (p > 0.68) tile('선택    Index Scan', 0, -1.85, 4.63, 0.68, 'teal', 0.17, 0.393)
}

export function descend({ text, tile, path }, p) {
  const leaves = sample.tree.separators.slice(4, 7)
  text('루트 페이지  ' + sample.tree.root, 0, 2.1, 0.37, 'soft')
  tile('2042', 0, 1.325, 1.9, 0.736, 'gold', 0.23, 0.45)
  leaves.forEach(({ page, from }, i) => {
    const x = (i - 1) * 2.74
    const active = page === 7 && p > 0.37
    path(
      [
        [0, 0.96],
        [0, 0.61],
        [x, 0.61],
        [x, 0.13],
      ],
      active ? phase(p, 0.34, 0.58) : 0
    )
    tile('리프  ' + page, x, -0.245, 2.36, 0.624, active ? 'teal' : 'muted', 0.2, 0.35)
    text(from + ' 이상', x, -0.934, 0.34, active ? 'teal' : 'soft')
  })
  if (p > 0.53) {
    const q = ease(p, 0.53, 0.86)
    tile('2042    →    (11, 7)', 0, mix(-0.245, -1.857, q), 4.53, 0.678, 'gold', 0.54, 0.435)
  }
}

export function pageIn({ text, tile, path, bearing }, p) {
  text('데이터 파일', -2.55, 2, 0.41, 'soft')
  text('공유 버퍼', 2.55, 2, 0.41, 'soft')
  for (let i = 0; i < 3; i++) {
    const y = 1.06 - i * 1.014
    tile('페이지 ' + (10 + i), -2.55, y, 2.54, 0.78, i === 1 ? 'gold' : 'muted', 0.14, 0.38)
    tile(i === 1 ? '빈 슬롯' : '사용 중', 2.55, y, 2.54, 0.78, 'muted', 0.14, 0.38)
  }
  path(
    [
      [-1.28, 0.044],
      [1.28, 0.044],
    ],
    phase(p, 0.12, 0.65)
  )
  const travel = ease(p, 0.16, 0.8)
  for (const sign of [-1, 1]) bearing(0, sign * 0.68, 0.252, sign * travel * 6)
  tile('페이지 11', mix(-2.55, 2.55, travel), 0.044, 2.54, 0.78, travel > 0.95 ? 'teal' : 'gold', 0.46, 0.383)
  text(travel < 0.94 ? '버퍼 미스   ·   파일에서 읽기' : '읽기 1회   ·   8 KiB', 0, -1.967, 0.402, 'gold')
}

export function fetchRow({ text, tile, wire }, p) {
  text('테이블 페이지 11', -1.535, 2.04, 0.416, 'gold')
  const target = sample.tree.sample.find((row) => row.id === 2042)
  sample.tree.sample.forEach(({ id, name, pos }, i) => {
    const y = 1.22 - i * 0.785
    const lit = pos === target.pos
    tile(pos, -3.34, y, 1.55, 0.64, lit ? 'gold' : 'muted', 0.14, 0.326)
    tile(id, -1.84, y, 1.24, 0.64, lit && p > 0.16 ? 'teal' : 'track', 0.14, 0.321)
    tile(name, -0.019, y, 2.15, 0.64, lit && p > 0.42 ? 'teal' : 'track', 0.14, 0.318)
  })
  wire(1.34, -2.07, 1.34, 1.697, 'muted', 0.04)
  text(p < 0.54 ? '가시성 검사' : '보이는 행', 2.8, 1.057, 0.37, 'soft')
  if (p > 0.54) {
    const q = ease(p, 0.55, 0.9)
    tile(target.name, mix(0, 2.822, q), -0.35, 2.156, 0.684, 'teal', 0.432, 0.391)
    text('✓', 2.821, 0.465, 0.49, 'teal')
  }
}

export function reuse({ text, tile, path }, p) {
  text('같은 키 2042를 한 번 더 조회', 0, 2, 0.407, 'ivory')
  const steps = ['루트 3', '리프 7', '테이블 11']
  steps.forEach((s, i) => {
    const x = (i - 1) * 2.69
    const lit = p > 0.12 + i * 0.24
    if (i)
      path(
        [
          [x - 1.68, 0.58],
          [x - 0.95, 0.58],
        ],
        phase(p, 0.24 * i - 0.04, 0.24 * i + 0.13),
        'teal'
      )
    tile(s, x, 0.58, 2.157, 0.85, lit ? 'teal' : 'muted', 0.17, 0.37)
    if (lit) text('적중', x, -0.29, 0.38, 'teal')
  })
  const plan = p < 0.62 ? sample.plans.cold : sample.plans.index
  tile(
    (p < 0.62 ? '첫 조회' : '재조회') +
      '     적중 ' +
      plan['Shared Hit Blocks'] +
      '     읽기 ' +
      plan['Shared Read Blocks'],
    0,
    -1.55,
    6.56,
    0.883,
    p < 0.62 ? 'berry' : 'green',
    0.16,
    0.393
  )
}
