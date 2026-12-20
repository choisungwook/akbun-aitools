import test from 'node:test'
import assert from 'node:assert/strict'
import lesson from '../references/postgres/lesson.js'
import data from '../references/postgres/measurements.json' with { type: 'json' }
import { timeline } from '../player/timeline.js'

const graph = timeline(lesson)

test('slider ticks recover the exact scene and exercise boundaries', () => {
  const slider = (value) => graph.seekTime(Number(value.toFixed(2)), 0.01)
  for (const shot of graph.shots) {
    for (const time of [shot.start, shot.stop, shot.end]) assert.equal(slider(time), time)
    assert.equal(graph.sample(slider(shot.start)).shot, shot)
    assert.equal(graph.sample(slider(shot.end)).shot, graph.shots[shot.number + 1] ?? shot)
  }
  assert.equal(slider(0.02), 0.02)
})

test('the same sample is obtained after forward and reverse seeking', () => {
  for (const shot of graph.shots) {
    assert.equal(graph.sample(shot.start).shot, shot)
    assert.equal(graph.sample(shot.end - 0.00001).shot, shot)
    const end = graph.sample(shot.end - 1)
    if (shot.action) {
      assert.equal(end.progress, 1, shot.title)
      assert.equal(end.focus, 1, shot.title)
    }
    for (const [i, value] of shot.flow.entries()) {
      const at = shot.start + ((i + 0.5) * shot.flight) / shot.flow.length
      const before = graph.sample(at)
      assert.equal(before.pass.value, value)
      assert.equal(before.pass.b, shot.route[i + 1])
      graph.sample(shot.end)
      const after = graph.sample(at)
      assert.deepEqual(after.pass, before.pass)
      for (const p of lesson.parts) assert.equal(after.motor(p.id), before.motor(p.id))
    }
  }
  assert.equal(graph.sample(-1).at, 0)
  assert.equal(graph.sample(Infinity).at, graph.seconds)
})

test('reject ambiguous or disconnected signals', () => {
  const first = lesson.chapters[1].shots[0]
  function reject(change, pattern) {
    assert.throws(
      () => timeline({ ...lesson, chapters: [{ name: 'test', shots: [{ ...first, ...change }] }] }),
      pattern
    )
  }
  reject({ route: ['client', 'bad'] }, /없는 부품/)
  reject({ route: ['client', 'tree'] }, /연결이 없습니다/)
  reject({ action: 'bad' }, /없는 동작/)
  reject({ flow: [] }, /전달값/)
  reject({ seconds: 0.1 }, /너무 짧습니다/)
  reject({ seconds: NaN }, /장면 시간/)
  reject({ open: true }, /외장 도입/)
  reject({ leg: -0.1 }, /전달 시간/)
  reject({ route: [], flow: [] }, /동작을 수행할 부품/)
  assert.throws(() => timeline({ ...lesson, links: [['absent', 'exec', [0, 1, 2]]] }), /연결 정보 오류/)
})

test('minimum duration is inclusive and the final operation remains visible', () => {
  const first = lesson.chapters[1].shots[0]
  const example = { ...first, action: undefined, seconds: 1.69 }
  const exact = timeline({ ...lesson, chapters: [{ name: 'boundary', shots: [example] }] })
  assert.equal(exact.seconds, 1.69)
  const end = graph.sample(graph.seconds)
  assert.equal(end.focus, 1)
  assert.equal(end.progress, 1)
  assert.equal(graph.sample(graph.seconds - 0.5 / 30).focus, 1)
})

test('scans consume page references and the executor determines output rows', () => {
  const incoming = []
  for (const shot of graph.shots) {
    shot.flow.forEach((name, i) => {
      if (shot.route[i] === 'cache' && shot.route[i + 1] === 'exec') incoming.push(name)
    })
  }
  assert.ok(incoming.length >= 7)
  assert.ok(
    incoming.every((name) => name.includes('페이지') || name === '버퍼 적중'),
    incoming.join(', ')
  )
})

test('every illustrated operation moves data within the working surface', () => {
  const used = new Set(graph.shots.map((s) => s.action).filter(Boolean))
  assert.equal(used.size, Object.keys(lesson.actions).length)
  const empty = () => {}
  const failures = new Set()
  for (const key of used) {
    const states = new Set()
    for (let i = 0; i <= 100; i++) {
      const tiles = []
      const tile = (value, x, y, w, h = 0.62) => {
        const within = Math.abs(x) + w / 2 <= 4.15 && Math.abs(y) + h / 2 <= 2.38
        if (!within) failures.add(key + ' / ' + value)
        tiles.push([value, x, y])
      }
      lesson.actions[key]({ tile, text: empty, wire: empty, path: empty, bearing: empty }, i / 100)
      states.add(JSON.stringify(tiles))
    }
    assert.ok(states.size > 1, key)
  }
  assert.deepEqual([...failures], [])
})

test('result sets agree with row filters, key lookups, aggregation and joins', () => {
  const { orders, drinks, plans, results, tree, inserted, pk, wal } = data
  const fields = ({ id, qty }) => ({ id, qty })
  const a = orders.filter((o) => o.qty >= 3),
    b = orders.filter((o) => o.drink_id === 2)
  assert.deepEqual(orders.map(fields), results.select)
  assert.deepEqual(a.map(fields), results.where)
  assert.equal(orders.length - a.length, plans.where['Rows Removed by Filter'])
  assert.deepEqual(
    [...a, ...b].map(({ id }) => ({ id })),
    results.union
  )
  const find = (id) => drinks.find((d) => d.id === id)?.name
  const join = orders.flatMap((o) => (find(o.drink_id) ? [{ id: o.id, name: find(o.drink_id) }] : []))
  assert.deepEqual(join, results.join)
  assert.equal(results.multi1[0].name, find(2))
  assert.equal(
    results.multi2[0].sum,
    b.reduce((n, r) => n + r.qty, 0)
  )
  assert.equal(results.sub[0].name, find(orders.find((o) => o.id === 4).drink_id))
  const user = tree.sample.find((o) => o.id === 2042)
  assert.equal(user.name, results.index[0].name)
  assert.equal(user.pos, '(11,7)')
  assert.equal(tree.separators.findLast((o) => o.from <= user.id).page, 7)
  assert.deepEqual(
    [plans.cold, plans.index].map((r) => [r['Shared Hit Blocks'], r['Shared Read Blocks']]),
    [
      [2, 1],
      [3, 0],
    ]
  )
  assert.equal(inserted.pos, pk.pos)
  assert.equal(plans.insert['WAL Records'], wal.length - 1)
  assert.deepEqual(
    wal.map((r) => r[1]),
    ['INSERT', 'INSERT_LEAF', 'COMMIT']
  )
})

test('changing the predicate or a join key changes the output without mutating observations', () => {
  const before = JSON.stringify(data)
  const scenarios = graph.shots.filter((s) => s.exercise)
  const empty = () => {}
  assert.equal(scenarios.length, 2)
  for (const scene of scenarios) {
    for (const [choice] of scene.exercise.options) {
      const variant = scene.exercise.select(choice)
      const final = []
      const tile = (value, x, y, w, h, material) => {
        if (material === 'teal' && x > 2) final.push(value)
      }
      variant.operation({ tile, text: empty, wire: empty, path: empty, bearing: empty }, 1)
      const isFilter = scene.action === 'filter'
      const expected = isFilter ? data.orders.filter((o) => o.qty >= choice).length : choice === 9 ? 5 : 6
      assert.equal(final.length, expected)
      assert.ok(variant.result.includes(expected + (isFilter ? '건' : '행')))
    }
  }
  assert.equal(JSON.stringify(data), before)
})

test('direct TID lookup always selects the target slot', () => {
  for (let frame = 0; frame <= 100; frame++) {
    const marked = []
    function tile(value, x, y, w, h, material) {
      if (material === 'gold') marked.push(value)
    }
    lesson.actions.fetchRow({ tile, text() {}, wire() {}, path() {} }, frame / 100)
    assert.deepEqual(marked, ['(11,7)'])
  }
})

test('tiles do not intersect in the same plane', () => {
  const conflicts = new Set()
  for (const [key, operation] of Object.entries(lesson.actions)) {
    for (let frame = 0; frame <= 1000; frame++) {
      const earlier = []
      function tile(value, x, y, w, h = 0.62, material, z = 0.13) {
        if (earlier.some((o) => z === o.z && Math.abs(x - o.x) * 2 < w + o.w && Math.abs(y - o.y) * 2 < h + o.h))
          conflicts.add(key)
        earlier.push({ x, y, w, h, z })
      }
      operation({ tile, text() {}, wire() {}, path() {}, bearing() {} }, frame / 1000)
    }
  }
  assert.deepEqual([...conflicts], [])
})

test('every source is linked to a chapter and has a unique HTTPS link', () => {
  const keys = Object.keys(lesson.shelf)
  const refs = new Set(lesson.chapters.flatMap((c) => c.refs))
  assert.deepEqual(refs, new Set(keys))
  const urls = keys.map((key) => new URL(lesson.shelf[key][3]))
  assert.equal(urls.length, new Set(urls.map((link) => link.href)).size)
  assert.ok(urls.every((link) => link.protocol === 'https:'))
  assert.ok(urls.filter((link) => link.hostname !== 'www.postgresql.org').length >= 10)
})
