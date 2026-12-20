import { ease, clamp, mix, phase } from '../../player/math.js'
import sample from './measurements.json' with { type: 'json' }
const { orders, drinks, results } = sample

function cursor(p, rows) {
  const step = p * rows.length
  const i = clamp(Math.floor(step), 0, rows.length - 1)
  return { i, f: step - i, row: rows[i] }
}
const drink = (d) => d.id + '    ' + d.name
const order = (o) => o.id + '      ' + o.drink_id

export function buildHash({ tile, text, path, bearing }, p) {
  const { i, f } = cursor(p, drinks)
  text('drinks', -2.81, 2.03, 0.41, 'ivory')
  text('해시 표', 2.8, 2.03, 0.409, 'teal')
  for (const sign of [-1, 1]) bearing(0, sign * 0.913, 0.381, sign * (i + ease(f, 0.03, 0.91)) * 2)
  tile('hash(id)', 0, 0.03, 2.28, 0.95, 'gold', 0.19, 0.472)
  drinks.forEach((d, j) => {
    const y = 1.2 - j * 0.804
    tile(drink(d), -2.8, y, 2.23, 0.65, i === j ? 'cream' : 'muted', 0.15, 0.401)
    tile(j < i ? drink(d) : '', 2.8, y, 2.23, 0.65, j < i ? 'teal' : 'track', 0.15, 0.401)
    if (i !== j) return
    const a = ease(f, 0.03, 0.4),
      b = ease(f, 0.46, 0.9)
    path(
      [
        [-1.66, y],
        [-1.36, y],
        [-1.36, 0],
        [-1.14, 0],
      ],
      a
    )
    path(
      [
        [1.14, 0],
        [1.36, 0],
        [1.36, y],
        [1.66, y],
      ],
      b,
      'teal'
    )
    const x = 2.8 * (a + b - 1)
    tile(drink(d), x, y * (1 - a + b), 2.23, 0.65, b > 0.44 ? 'teal' : 'cream', 0.57, 0.401)
  })
  text('저장한 키   ' + (i + Number(f > 0.79)) + ' / 4', 0, -2, 0.39, 'gold')
}

export function probe({ tile, text, path }, p, input = orders) {
  const { i, f, row } = cursor(p, input)
  const match = drinks.findIndex((d) => d.id === row.drink_id)
  const q = ease(f, 0.02, 0.32),
    v = ease(f, 0.53, 0.86)
  const y = (j) => 1.29 - j * 0.548
  const h = (j) => 0.94 - j * 0.694
  const hit = match >= 0
  const dest = hit ? h(match) : -1.66
  const out = input.slice(0, i).flatMap((o) => {
    const d = drinks.find((r) => r.id === o.drink_id)
    return d ? [{ id: o.id, name: d.name }] : []
  })
  text('주문   키', -3.15, 2.03, 0.366, 'soft')
  text('해시 표', 0, 2.03, 0.397, 'gold')
  text('주문   이름', 3.02, 2.03, 0.361, 'teal')
  input.forEach((o, j) => {
    if (j <= i) return
    tile(order(o), -3.15, y(j), 1.78, 0.48, 'muted', 0.15, 0.335)
  })
  drinks.forEach((d, j) => {
    tile(drink(d), 0, h(j), 2.12, 0.61, j === match && f > 0.32 ? 'gold' : 'track', 0.14, 0.382)
  })
  path(
    [
      [-2.25, y(i)],
      [-1.45, y(i)],
      [-1.45, dest],
      [-1, dest],
    ],
    phase(f, 0, 0.35)
  )
  if (hit)
    path(
      [
        [1, dest],
        [1.52, dest],
        [1.52, y(out.length)],
        [2.02, y(out.length)],
      ],
      phase(f, 0.49, 0.89),
      'teal'
    )
  if (f < 0.49) {
    tile(row.id, -3.519, y(i), 0.786, 0.49, 'cream', 0.49, 0.35)
    tile(row.drink_id, mix(-2.68, -1.641, q), mix(y(i), dest, q), 0.831, 0.49, hit ? 'gold' : 'rose', 0.49, 0.35)
  }
  if (f > 0.31 && hit) text(row.drink_id + ' = ' + drinks[match].id, 0, -2.01, 0.385, 'teal')
  if (!hit && f > 0.31) tile(row.drink_id + '   ·   짝 없음', 0, -1.9, 2.81, 0.626, 'rose', 0.55, 0.36)
  out.forEach((o, j) => tile(drink(o), 3.02, y(j), 2.14, 0.49, 'teal', 0.18, 0.354))
  if (f >= 0.49 && hit) {
    const pair = drink({ id: row.id, name: drinks[match].name })
    tile(pair, mix(0, 3.02, v), mix(dest, y(out.length), v), 2.14, 0.54, 'teal', 0.48, 0.367)
  }
  text('결과  ' + (out.length + Number(v > 0.83 && hit)) + '행', 3.02, -2.04, 0.39, 'teal')
}

export function split({ tile, text, path }, p) {
  text('Simple Query', 0, 2, 0.46, 'gold')
  const turn = ease(p, 0.18, 0.6)
  tile('SELECT  …', mix(-1.856, -2.3, turn), mix(0.68, -0.387, turn), 3.06, 0.815, 'cream', 0.18, 0.446)
  tile('SELECT  …', mix(1.856, 2.3, turn), mix(0.68, -0.387, turn), 3.06, 0.815, 'cream', 0.18, 0.446)
  text(';', 0, 0.72, 0.86, 'gold')
  for (const k of [-1, 1]) {
    path(
      [
        [0, 1.53],
        [0, 1.24],
        [k * 2.3, 1.24],
        [k * 2.3, 0.04],
      ],
      phase(p, 0.17, 0.7)
    )
    if (p > 0.57) text(k === -1 ? '① 음료 이름' : '② 주문 수량', k * 2.3, -1.32, 0.432, k === -1 ? 'teal' : 'ivory')
  }
  if (p > 0.72) text('문법 검사 완료   ·   두 문장을 순서대로 실행', 0, -2.06, 0.34, 'soft')
}

function lookup({ text, tile, path }, p, key, condition) {
  const { i, f } = cursor(p, drinks)
  const match = drinks.find((d) => d.id === key)
  const offset = (j) => 1.21 - j * 0.836
  text('drinks', -2.8, 2, 0.431, 'ivory')
  tile(condition, 0.7, 1.47, 3.148, 0.676, 'gold', 0.16, 0.396)
  const k = ease(p, (key - 1 + 0.43) / 4, (key + 0.58) / 4)
  const y = offset(key - 1)
  drinks.forEach((d, j) => {
    const active = i === j
    tile(
      drink(d),
      -2.8,
      offset(j),
      2.23,
      0.668,
      d === match && k > 0 ? 'teal' : active ? 'cream' : 'muted',
      0.15,
      0.396
    )
    if (active)
      path(
        [
          [-1.6, offset(j)],
          [-1.18, offset(j)],
          [-1.18, 1.46],
          [-0.89, 1.46],
        ],
        phase(f, 0, 0.49)
      )
  })
  text('출력 열   name', 1.66, -0.147, 0.38, 'soft')
  path(
    [
      [-1.68, y],
      [-1.22, y],
      [-1.22, -1.01],
      [0.74, -1.01],
    ],
    k,
    'teal'
  )
  if (k > 0) tile(match.name, mix(-2.47, 1.66, k), mix(y, -1.01, k), 2.332, 0.83, 'teal', 0.54, 0.55)
}
export function firstLookup(draw, p) {
  lookup(draw, p, 2, 'id = 2')
}

export function sum({ text, tile, path }, p) {
  text('drink_id = 2', -2.41, 2, 0.399, 'gold')
  text('sum(qty)', 2.59, 2, 0.423, 'teal')
  const { i, f, row } = cursor(p, orders)
  const pass = row.drink_id === 2
  const done = orders.slice(0, i + Number(f > 0.81)).filter((o) => o.drink_id === 2)
  const total = done.reduce((a, b) => a + b.qty, 0)
  const y = (j) => 1.36 - j * 0.596
  orders.forEach((o, j) => {
    const accepted = o.drink_id === 2
    tile(
      '키 ' + o.drink_id + '      수량 ' + o.qty,
      -2.47,
      y(j),
      2.99,
      0.526,
      i === j ? 'gold' : j < i && accepted ? 'teal' : 'muted',
      0.16,
      0.341
    )
  })
  tile(total || '—', 2.59, 0.58, 2.438, 1.48, 'green', 0.14, 0.882)
  if (pass) {
    const q = ease(f, 0.17, 0.825)
    path(
      [
        [-0.95, y(i)],
        [0.14, y(i)],
        [0.14, 0.58],
        [1.38, 0.58],
      ],
      q,
      'teal'
    )
    if (f < 0.83) tile('+ ' + row.qty, mix(-1.69, 2.52, q), mix(y(i), 0.58, q), 1.021, 0.569, 'teal', 0.54, 0.392)
  }
  if (total) text(done.map((r) => r.qty).join(' + ') + ' = ' + total, 2.59, -0.888, 0.497, 'teal')
  text('검사한 주문   ' + (i + Number(f > 0.81)) + ' / 6', 2.41, -1.884, 0.343, 'soft')
}

export function twoResults({ tile, text, path }, p) {
  text('요청 1개    ·    문장 2개', 0, 2.07, 0.431, 'ivory')
  const sets = [
    ['①  name', results.multi1[0].name],
    ['②  sum', results.multi2[0].sum],
  ]
  sets.forEach(([label, result], i) => {
    const x = i === 0 ? -2.1 : 2.1
    const q = ease(p, 0.01 + i * 0.36, 0.32 + i * 0.36)
    text(label, x, 1.25, 0.39, 'soft')
    path(
      [
        [x, 0.83],
        [x, -0.09],
      ],
      q
    )
    if (q > 0) tile(result, x, mix(0.849, -0.124, q), 2.69, 0.941, 'teal', 0.24, 0.565)
    if (q === 1) text('SELECT 1', x, -0.936, 0.343, 'teal')
  })
  if (p > 0.69) tile('ReadyForQuery', 0, -1.901, 4.8, 0.652, 'gold', 0.2, 0.414)
}

export function innerQuery({ text, tile, path }, p) {
  const match = orders.find((o) => o.id === 4)
  text('InitPlan   ·   주문 4번 찾기', 0, 2, 0.415, 'gold')
  const { i } = cursor(phase(p, 0, 0.69), orders)
  orders.forEach((o, j) => {
    const x = (j - 2.5) * 1.291
    tile(o.id, x, 1.14, 1.076, 0.68, o === match && i >= j ? 'teal' : i === j ? 'gold' : 'muted', 0.17, 0.403)
    tile(o.drink_id, x, 0.268, 1.076, 0.68, o === match && i >= j ? 'teal' : 'track', 0.17, 0.389)
  })
  const t = ease(p, 0.48, 0.85)
  path(
    [
      [0.646, -0.081],
      [0.646, -0.721],
      [0, -0.721],
      [0, -1.46],
    ],
    t,
    'teal'
  )
  if (t > 0)
    tile('drink_id   =   ' + match.drink_id, 0.646 * (1 - t), mix(0.268, -1.604, t), 3.92, 0.811, 'teal', 0.58, 0.471)
}
export function outerQuery(draw, p) {
  lookup(draw, p, orders.find((o) => o.id === 4).drink_id, 'id = 3')
}

export function append({ text, tile, path, bearing }, p) {
  const branches = [orders.filter((o) => o.qty >= 3), orders.filter((o) => o.drink_id === 2)]
  const stream = branches.flat()
  const { i, f } = cursor(p, stream)
  const x = (j) => (j - 1.5) * 1.59
  for (let j = 0; j < 2; j++) {
    const a = j === 0 ? -2.22 : 2.22
    const active = j === Math.floor(i / 2)
    text(j === 0 ? 'qty ≥ 3' : 'drink_id = 2', a, 2.048, 0.425, active ? 'gold' : 'soft')
    path(
      [
        [a, 1],
        [a, 0.62],
        [0, 0.62],
        [0, 0.32],
      ],
      active ? phase(f, 0.06, 0.446) : 0
    )
    branches[j].forEach((o, k) => {
      if (j * 2 + k > i) tile(o.id, a + (k - 0.5) * 1.41, 1.325, 1.14, 0.603, 'cream', 0.21, 0.399)
    })
  }
  for (const sign of [-1, 1]) bearing(1.9 * sign, -0.044, 0.438, sign * (f + i) * 2)
  tile('Append', 0, -0.037, 2.736, 0.722, 'gold', 0.21, 0.433)
  text('id', -3.76, -1.574, 0.357, 'soft')
  stream.forEach((o, j) => {
    if (j < i) tile(o.id, x(j), -1.574, 1.216, 0.707, 'teal', 0.23, 0.407)
    if (j !== i) return
    const q = ease(f, 0.02, 0.399),
      v = ease(f, 0.49, 0.869)
    const from = (j < 2 ? -2.22 : 2.22) + ((j % 2) - 0.5) * 1.41
    path(
      [
        [0, -0.401],
        [0, -0.835],
        [x(j), -0.835],
        [x(j), -1.24],
      ],
      v,
      'teal'
    )
    tile(
      o.id,
      from * (1 - q) + x(j) * v,
      mix(1.325, -0.037, q) - 1.537 * v,
      1.215,
      0.7,
      v > 0.46 ? 'teal' : 'cream',
      0.545,
      0.423
    )
  })
}
