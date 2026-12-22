import { expect, test } from 'claude-code/testing'
import type { Engine } from 'claude-code/testing'

const CURRENT = '11111111-1111-4111-8111-111111111111'
const OTHER = '22222222-2222-4222-8222-222222222222'
const OLDEST = '33333333-3333-4333-8333-333333333333'
const DIR = '/home/u/.claude/projects/-work'

const PANE = {
  plugin: 'akbun-session-list',
  component: 'Pane',
  requestId: 'session-list',
  props: {
    title: 'Sessions',
    isFocused: false,
    bodyColumns: 48,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 24 },
    view: {},
  },
} as const

const TAILS: Record<string, string> = {
  [CURRENT]: '{"type":"ai-title","aiTitle":"지금 세션"}\n',
  [OTHER]: '{"type":"ai-title","aiTitle":"배포 스크립트 수정"}\n',
  [OLDEST]: '{"type":"last-prompt","lastPrompt":"로그 분석해줘"}\n',
}

type On = Parameters<Extract<Parameters<typeof test>[1], (...args: never[]) => unknown>>[1]

// /session-list를 실행해 목록을 읽고 pane을 연다
const openList = ($: Engine) => $.command.run({ command: 'session-list' } as Parameters<Engine['command']['run']>[0])

// 엔진 자리에서 답한다. 세션 3개(수정 시각 순서: CURRENT, OTHER, OLDEST)와 uuid가 아닌 파일 하나
function fakeEngine(on: On, env: Record<string, string> = {}, recentId?: string) {
  const calls = { run: [] as string[][], removed: [] as string[], loaded: [] as string[], toasts: [] as string[], copied: [] as string[] }
  const store: Record<string, unknown> = {}
  const files = new Set([CURRENT, OTHER, OLDEST])
  // 목록을 읽은 뒤 다른 패널이 기록한 transcript의 경로
  const touched = { path: '' }

  on('command.register', () => ({ value: { command: 'session-list' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('clock.every', () => ({ value: undefined }))
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.id', () => ({ value: CURRENT }))
  on('session.cwd', () => ({ value: '/work' }))
  on('session.info', () => ({ value: { transcriptPath: `${DIR}/${CURRENT}.jsonl` } as never }))
  on('fs.list', () => ({
    value: [
      ...[OLDEST, CURRENT, OTHER].filter(id => files.has(id)).map(id => ({ name: `${id}.jsonl`, kind: 'file' as const, size: 100, mtimeMs: id === recentId ? Date.now() + 60_000 : id === CURRENT ? 3000 : id === OTHER ? 2000 : 1000, isLink: false })),
      { name: 'notes.jsonl', kind: 'file' as const, size: 1, mtimeMs: 9000, isLink: false },
      { name: CURRENT, kind: 'dir' as const, size: 0, mtimeMs: 0, isLink: false },
    ],
  }))
  on('fs.stat', (_, e) => ({ value: { kind: 'file' as const, size: 100, mtimeMs: e.path === touched.path ? Date.now() : 0, isLink: false, version: 1 } }))
  on('fs.read', (_, e) => ({ value: TAILS[e.path.slice(DIR.length + 1, -'.jsonl'.length)] ?? '' }))
  on('fs.remove', (_, e) => {
    calls.removed.push(e.path)
    files.delete(e.path.slice(DIR.length + 1, -'.jsonl'.length))
    return { value: undefined }
  })
  on('store.get', (_, e) => ({ value: store[e.key] }))
  on('store.set', (_, e) => {
    store[e.key] = e.value
    return { value: undefined }
  })
  on('env.get', (_, e) => ({ value: env[e.name] }))
  on('process.run', (_, e) => {
    calls.run.push([...e.argv])
    const stdout = e.argv[2] === 'split' ? '{"id":"1","result":{"type":"pane","pane":{"pane_id":"w1:p9"}}}' : ''
    return { value: { exitCode: 0, stdout, stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }
  })
  on('session.load', (_, e) => {
    calls.loaded.push(String(e.id))
    // 테스트에서는 엔진만 { id }를 답할 수 있어 거절로 답한다
    return { skip: '테스트' }
  })
  on('ui.toast', (_, e) => {
    calls.toasts.push(String(e.text))
    return { value: undefined }
  })
  on('ui.copy', (_, e) => {
    calls.copied.push(e.text)
    return { value: { isCopied: true } }
  })

  return { calls, store, touched }
}

const HERDR = { HERDR_ENV: '1', HERDR_PANE_ID: 'w1:p1', HERDR_BIN_PATH: '/opt/herdr' }

test('세션을 최근 순으로 나열하고 uuid가 아닌 파일은 뺀다', async ($, on) => {
  fakeEngine(on)
  await openList($)

  const desktop = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect((await desktop.find({ type: 'Text', text: /^세션/ }))?.text).toBe('세션 3개')
  expect((await desktop.find({ key: `row:${CURRENT}` }))?.text).toMatch(/^● 지금 세션/)
  expect((await desktop.find({ key: `row:${OLDEST}` }))?.text).toMatch(/^로그 분석해줘/)
  await desktop.unmount()

  const terminal = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const client = await terminal.find({ type: 'Client' })
  expect((client?.props.props as { rows: { id: string }[] }).rows.map(row => row.id)).toEqual([CURRENT, OTHER, OLDEST])
  await terminal.unmount()
})

test('터미널에서 오른쪽 클릭은 그 줄의 메뉴를 열고 왼쪽 클릭은 선택만 한다', async ($, on) => {
  fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.pointer({ type: 'down', x: 3, y: 1, button: 'left' })
  expect(await ui.find({ key: 'act:open' })).toBe(undefined)

  await ui.pointer({ type: 'down', x: 3, y: 1, button: 'right' })
  expect(await ui.find({ key: 'act:open' })).toBeTruthy()
  expect((await ui.find({ type: 'Text', text: /배포/ }))?.text).toBe('배포 스크립트 수정')

  await ui.press({ key: 'act:close' })
  expect(await ui.find({ key: 'act:open' })).toBe(undefined)
  await ui.unmount()
})

test('현재 세션 메뉴에는 열기·삭제가 없다', async ($, on) => {
  fakeEngine(on, HERDR)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.pointer({ type: 'down', x: 0, y: 0, button: 'right' })
  expect(await ui.find({ key: 'act:open' })).toBe(undefined)
  expect(await ui.find({ key: 'act:split-right' })).toBe(undefined)
  expect(await ui.find({ key: 'act:delete' })).toBe(undefined)
  expect(await ui.find({ key: 'act:detach' })).toBeTruthy()
  expect(await ui.find({ key: 'act:rename' })).toBeTruthy()
  await ui.unmount()
})

test('이 창에서 열기는 그 세션을 불러오고 거절되면 이유를 알린다', async ($, on) => {
  const { calls } = fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:open' })

  expect(calls.loaded).toEqual([OTHER])
  expect(calls.toasts).toEqual(['열지 못함: 테스트'])
  await ui.unmount()
})

test('herdr에서는 pane을 나눈 뒤 새 pane에서 claude --resume을 실행한다', async ($, on) => {
  const { calls } = fakeEngine(on, HERDR)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.pointer({ type: 'down', x: 0, y: 1, button: 'right' })
  await ui.press({ key: 'act:split-down' })

  expect(calls.run).toEqual([
    ['/opt/herdr', 'pane', 'split', 'w1:p1', '--direction', 'down', '--cwd', '/work', '--focus'],
    ['/opt/herdr', 'pane', 'run', 'w1:p9', `claude --resume ${OTHER}`],
  ])
  expect(calls.toasts.at(-1)).toBe('새 패널에서 열었습니다: 배포 스크립트 수정')
  await ui.unmount()
})

test('tmux에서는 split-window로 열고 현재 pane은 break-pane으로 뗀다', async ($, on) => {
  const { calls } = fakeEngine(on, { TMUX: '/tmp/tmux-1/default,1,0', TMUX_PANE: '%3' })
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.pointer({ type: 'down', x: 0, y: 1, button: 'right' })
  await ui.press({ key: 'act:split-right' })
  await ui.press({ key: 'new-split' })
  await ui.pointer({ type: 'down', x: 0, y: 0, button: 'right' })
  await ui.press({ key: 'act:detach' })

  expect(calls.run).toEqual([
    ['tmux', 'split-window', '-h', '-t', '%3', '-c', '/work', 'claude', '--resume', OTHER],
    ['tmux', 'split-window', '-h', '-t', '%3', '-c', '/work', 'claude'],
    ['tmux', 'break-pane', '-s', '%3'],
  ])
  await ui.unmount()
})

test('herdr·tmux 밖에서는 명령을 실행하지 않고 실행 명령을 복사한다', async ($, on) => {
  const { calls } = fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.pointer({ type: 'down', x: 0, y: 2, button: 'right' })
  await ui.press({ key: 'act:split-right' })

  expect(calls.run).toEqual([])
  expect(calls.copied).toEqual([`claude --resume ${OLDEST}`])
  await ui.unmount()
})

test('이름 변경은 store에 저장하고 목록 제목을 바꾼다. 비우면 원래 제목으로 돌아간다', async ($, on) => {
  const { store } = fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:rename' })
  await ui.input({ key: 'rename', text: '배포\n작업' })
  expect(store.labels).toEqual({ [OTHER]: '배포 작업' })
  expect((await ui.find({ key: `row:${OTHER}` }))?.text).toMatch(/^배포 작업/)

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:rename' })
  await ui.input({ key: 'rename', text: ' ' })
  expect(store.labels).toEqual({})
  expect((await ui.find({ key: `row:${OTHER}` }))?.text).toMatch(/^배포 스크립트 수정/)
  await ui.unmount()
})

test('삭제는 확정을 눌러야 transcript를 지운다', async ($, on) => {
  const { calls } = fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:delete' })
  expect(calls.removed).toEqual([])
  await ui.press({ key: 'act:cancel' })
  expect(calls.removed).toEqual([])

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:delete' })
  await ui.press({ key: 'act:delete-confirm' })
  expect(calls.removed).toEqual([`${DIR}/${OTHER}.jsonl`])
  expect(await ui.find({ key: `row:${OTHER}` })).toBe(undefined)
  expect((await ui.find({ type: 'Text', text: /^세션/ }))?.text).toBe('세션 2개')
  await ui.unmount()
})

test('목록이 키를 쥐고 있을 때 ↓·m으로 메뉴를 열고 메뉴 단축키를 넘겨받아 실행한다', async ($, on) => {
  const { calls } = fakeEngine(on, { TMUX: '1', TMUX_PANE: '%3' })
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.key({ key: 'down' })
  await ui.key({ key: 'down' })
  await ui.key({ key: 's' })
  expect(calls.run).toEqual([])

  await ui.key({ key: 'm' })
  expect((await ui.find({ type: 'Text', text: /배포/ }))?.text).toBe('배포 스크립트 수정')
  await ui.key({ key: 's' })
  expect(calls.run).toEqual([['tmux', 'split-window', '-h', '-t', '%3', '-c', '/work', 'claude', '--resume', OTHER]])

  await ui.key({ key: 'q' })
  expect(await ui.find({ key: 'act:open' })).toBe(undefined)
  await ui.unmount()
})

test('방금까지 기록된 세션은 다른 패널에서 실행 중일 수 있어 열지도 지우지도 않는다', async ($, on) => {
  const { calls } = fakeEngine(on, {}, OTHER)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:open' })
  await ui.press({ key: 'act:delete' })
  await ui.press({ key: 'act:delete-confirm' })

  expect(calls.loaded).toEqual([])
  expect(calls.removed).toEqual([])
  expect(calls.toasts.length).toBe(2)
  await ui.unmount()
})

test('이름 입력란은 비어 있어, 바꾸지 않고 저장해도 자동 제목이 이름으로 굳지 않는다', async ($, on) => {
  const { store } = fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:rename' })
  const input = await ui.find({ type: 'Input', key: 'rename' })
  expect(input?.props.value).toBe(undefined)
  expect(input?.props.placeholder).toBe('배포 스크립트 수정')
  await ui.input({ key: 'rename', text: '' })
  expect(store.labels).toEqual({})
  await ui.unmount()
})

test('목록을 읽은 뒤 다른 패널이 기록한 세션은 삭제 직전에 다시 확인해 지우지 않는다', async ($, on) => {
  const { calls, touched } = fakeEngine(on)
  await openList($)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:delete' })
  touched.path = `${DIR}/${OTHER}.jsonl`
  await ui.press({ key: 'act:delete-confirm' })
  await ui.press({ key: `row:${OTHER}` })
  await ui.press({ key: 'act:open' })

  expect(calls.removed).toEqual([])
  expect(calls.loaded).toEqual([])
  await ui.unmount()
})
