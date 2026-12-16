import test from 'node:test'
import assert from 'node:assert/strict'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { requireNewPath, publish } from './output.mjs'
import { size, recording } from './recording.mjs'

test('refuse an existing destination both before and after encoding', async (t) => {
  const dir = await mkdtemp(join(tmpdir(), 'iris-output-'))
  t.after(() => rm(dir, { recursive: true, force: true }))
  const video = join(dir, 'temporary.mp4')
  const dest = join(dir, 'lesson.mp4')
  requireNewPath(dest)
  await writeFile(video, '')
  await assert.rejects(publish(video, dest), /비어/)
  await writeFile(video, 'first')
  await publish(video, dest)
  assert.throws(() => requireNewPath(dest), /이미 있는/)
  await writeFile(video, 'second')
  await assert.rejects(publish(video, dest), { code: 'EEXIST' })
  assert.equal(await readFile(dest, 'utf8'), 'first')
})

test('no chapter or canvas is required for a timed recording', () => {
  assert.deepEqual(recording({ seconds: 1.01 }), { frames: 31, count: 0, metadata: ';FFMETADATA1\n' })
  for (const seconds of [0, -1, Infinity, NaN]) assert.throws(() => recording({ seconds }), /총 시간/)
})

test('decimal inputs keep whole frames and half-millisecond ties', () => {
  assert.equal(recording({ seconds: 8.3 }).frames, 249)
  assert.equal(recording({ seconds: 8.300001 }).frames, 250)
  for (let n = 1; n <= 9000; n++) assert.equal(recording({ seconds: n / 30 }).frames, n)
  assert.equal(recording({ seconds: 1e-7 }).frames, 1)
  assert.throws(() => recording({ seconds: 1e308 }), /너무 깁니다/)
  const chapters = [{ name: '끝', start: 0.5, end: 0.5005 }]
  assert.match(recording({ seconds: 1, chapters }).metadata, /END=501/)
})

test('the output size accepts even dimensions including the minimum', () => {
  assert.deepEqual(size(['240', '900']), [240, 900])
  for (const pair of [[238, 240], [640, 241], [720], ['bad', 500]]) assert.throws(() => size(pair), /픽셀/)
})

test('chapter times share endpoints, round to milliseconds and preserve reserved punctuation', () => {
  const chapters = [
    { name: '1#2=X', start: 0, end: 0.8205 },
    { name: '가\n나', start: 0.8205, end: 1 },
  ]
  const { frames, metadata, count } = recording({ seconds: 1, chapters })
  assert.equal(frames, 30)
  assert.equal(count, 2)
  assert.ok(metadata.includes('END=821\ntitle=1\\#2\\=X'))
  assert.ok(metadata.includes('START=821\nEND=1000\ntitle=가 나'))
})

test('reject malformed, unordered and sub-millisecond empty chapters', () => {
  const sample = { name: 'A', start: 0, end: 1 }
  for (const invalid of [{ name: '' }, { start: 0.5 }, { end: 3 }, { start: NaN }, { end: 1.0004 }]) {
    const chapters = [sample, { ...sample, start: 1, end: 2, ...invalid }]
    assert.throws(() => recording({ seconds: 2, chapters }), /단원/)
  }
  assert.throws(() => recording({ seconds: 1, chapters: {} }), /단원/)
})
