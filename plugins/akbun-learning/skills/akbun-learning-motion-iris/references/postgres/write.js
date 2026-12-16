import { ease, mix, phase } from '../../player/math.js'
import sample from './measurements.json' with { type: 'json' }

const { inserted: row, pk, wal, orders } = sample
const pos = pk.pos.replace(',', ', ')
const columns = ['id', 'drink_id', 'qty']
const logLabel = ([source, type]) => (source === 'Transaction' ? type : source + ' · ' + type)

export function values({ tile, text, path }, p) {
  columns.forEach((name, i) => {
    const x = (i - 1) * 2.55
    const q = ease(p, 0.08 + i * 0.106, 0.44 + i * 0.106)
    const v = ease(p, 0.63, 0.87)
    const dest = (i - 1) * 1.276
    text(name, x, 2, 0.417, 'gold')
    path(
      [
        [x, 1.71],
        [x, 0.91],
        [x, 0.11],
        [dest, -0.76],
      ],
      q
    )
    tile(row[name], mix(x, dest, v), mix(1.259, -0.32, q) - 0.74 * v, 1.16, 0.744, 'cream', 0.24, 0.477)
    if (q === 1 && v < 0.86) text('integer', x, 0.563, 0.349, 'teal')
  })
  if (p > 0.79) text('삽입할 행', 0, -1.956, 0.378, 'teal')
}

export function insertRow({ tile, text, path }, p) {
  text('공유 버퍼   ·   orders   ·   페이지 0', 0, 2.029, 0.403, 'gold')
  const x = (i) => (i - 3) * 1.124
  for (let i = 0; i <= 6; i++) {
    text(i + 1, x(i), 1.26, 0.337, 'soft')
    tile(orders[i]?.id ?? '', x(i), 0.59, 0.968, 0.673, 'muted', 0.12, 0.409)
  }
  const q = ease(p, 0.089, 0.56)
  path(
    [
      [0, -0.52],
      [x(6), -0.52],
      [x(6), 0.21],
    ],
    q
  )
  tile(row.id, x(6) * q, mix(-0.536, 0.59, q), 0.968, 0.673, 'teal', 0.422, 0.421)
  if (p > 0.5) {
    const v = ease(p, 0.53, 0.816)
    text('행 위치   ' + pos, -2.18, -1.581, 0.388, 'teal')
    tile(logLabel(wal[0]), mix(2.175, 1.995, v), mix(0.59, -1.578, v), 3.87, 0.667, 'gold', 0.723, 0.347)
  }
}

export function indexRow({ text, tile, path }, p) {
  text('기본 키 인덱스   ·   orders_pkey', 0, 2.055, 0.397, 'gold')
  const x = (i) => (i - 3) * 1.126
  for (let i = 0; i <= 6; i++) {
    const on = p > 0.16 && i === 6
    tile(i === 6 && !on ? '' : i + 1, x(i), 1.19, 0.993, 0.637, on ? 'gold' : 'muted', 0.14, 0.402)
    path(
      [
        [x(i), 0.873],
        [x(i), 0.172],
      ],
      on ? phase(p, 0.25, 0.65) : 0
    )
    const tid = i === 6 ? pk.pos : '(0,' + (i + 1) + ')'
    tile(on || i !== 6 ? tid : '', x(i), -0.148, 1.035, 0.601, on ? 'teal' : 'track', 0.172, 0.304)
  }
  const q = ease(p, 0.47, 0.815)
  if (q > 0) tile(logLabel(wal[1]), mix(1.191, 0, q), mix(-0.15, -1.489, q), 5.86, 0.742, 'gold', 0.539, 0.391)
}

export function flush({ text, tile, path, bearing }, p) {
  text('WAL 버퍼', -2.243, 2.02, 0.397, 'soft')
  text('WAL 파일', 2.243, 2.02, 0.397, 'teal')
  wal.forEach((record, i) => {
    const y = 1.22 - i * 0.919
    const q = ease(p, 0.285 + i * 0.123, 0.489 + i * 0.123)
    const label = logLabel(record)
    tile(i < 2 || p > 0.126 ? label : '', -2.243, y, 3.686, 0.697, 'muted', 0.143, 0.32)
    tile('', 2.243, y, 3.686, 0.697, 'track', 0.143, 0.32)
    path(
      [
        [-0.396, y],
        [0.396, y],
      ],
      q
    )
    bearing(0, y, 0.242, -q * 7)
    if (i < 2 || p > 0.126) tile(label, mix(-2.243, 2.243, q), y, 3.686, 0.696, q > 0.92 ? 'teal' : 'gold', 0.46, 0.32)
  })
  if (p < 0.736) text('커밋 레코드까지 기록', 0, -1.813, 0.403, 'gold')
  else tile('동기 커밋   ·   저장 완료', 0, -1.813, 5.426, 0.815, 'teal', 0.14, 0.424)
}

export function commit({ tile, text, path }, p) {
  const q = ease(p, 0.02, 0.49)
  const v = ease(p, 0.44, 0.84)
  text('서버', -2.787, 2, 0.414, 'soft')
  text('앱', 2.787, 2, 0.414, 'teal')
  tile('WAL 저장', -2.787, 1.095, 2.372, 0.71, 'green', 0.17, 0.391)
  path(
    [
      [-1.582, 1.095],
      [1.582, 1.095],
    ],
    q,
    'teal'
  )
  tile('COMMIT', mix(-1.388, 2.787, q), 1.095, 2.369, 0.712, 'teal', 0.51, 0.429)
  text('변경된 데이터 페이지', -2.413, -0.186, 0.367, 'soft')
  text('데이터 파일', 2.566, -0.186, 0.367, 'soft')
  path(
    [
      [-1.395, -1.083],
      [1.358, -1.083],
    ],
    v
  )
  tile('페이지 0', -2.59, -1.083, 2.36, 0.69, 'muted', 0.14, 0.37)
  if (v > 0) tile('페이지 0', mix(-2.59, 2.59, v), -1.083, 2.36, 0.69, 'cream', 0.42, 0.37)
  text('데이터 페이지를 나중에 쓰는 경우', 0, -2.032, 0.346, 'gold')
}
