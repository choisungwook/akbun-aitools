import { expect, test } from 'claude-code/testing'
import type { Engine } from 'claude-code/testing'

const PLUGIN = 'akbun-message-queue'

const BAND = {
  plugin: PLUGIN,
  component: 'AbovePrompt',
  props: {
    hasSurvey: false,
    isCollapsed: false,
    isWorking: true,
    maxRows: 12,
    bodyColumns: 80,
    scroll: { offset: 0, bodyRows: 12 },
    view: {},
  },
} as const

type On = Parameters<Extract<Parameters<typeof test>[1], (...args: never[]) => unknown>>[1]

// void로 띄운 전송이 끝날 때까지 기다리는 데 쓴다. state.set이 올 때마다 깨운다.
const setWaiters: Array<() => void> = []

async function waitFor(isDone: () => boolean) {
  while (!isDone()) {
    await new Promise<void>(wake => setWaiters.push(wake))
  }
}

// 엔진 대신 $.state를 메모리로 답한다. 테스트가 값을 심고 읽어 본다.
function fakeState(on: On, seed: Record<string, unknown>) {
  const values: Record<string, unknown> = { ...seed }
  let version = 1
  on('state.get', (_, e) => ({ value: { value: values[e.key], version } }))
  on('state.set', (_, e) => {
    values[e.key] = e.value
    version += 1
    setWaiters.splice(0).forEach(wake => wake())

    return { value: { isSet: true, version } }
  })

  return values
}

const QUEUE = [
  { id: 'a', text: 'first message' },
  { id: 'b', text: 'second message' },
]

test('대기열이 비어 있으면 band를 그리지 않는다', async ($, on) => {
  fakeState(on, { queue: [] })

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface })
    expect(await ui.find({ type: 'Text', text: /Queued messages/ })).toBe(undefined)
    await ui.unmount()
  }
})

test('대기 메시지마다 Send now, Edit, Cancel 버튼을 그린다', async ($, on) => {
  fakeState(on, { queue: QUEUE })

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...BAND, surface })
    expect((await ui.find({ type: 'Text', text: /Queued messages/ }))?.text).toBe('Queued messages (2)')
    expect((await ui.find({ key: 'send-a' }))?.text).toBe('Send now')
    expect((await ui.find({ key: 'edit-b' }))?.text).toBe('Edit')
    expect((await ui.find({ key: 'cancel-b' }))?.text).toBe('Cancel')
    await ui.unmount()
  }
})

test('Cancel은 그 메시지만 대기열에서 뺀다', async ($, on) => {
  const values = fakeState(on, { queue: QUEUE })

  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  await ui.press({ key: 'cancel-a' })

  expect(values.queue).toEqual([QUEUE[1]])
  await ui.unmount()
})

test('Edit은 메시지를 입력창에 넣고 대기열에서 뺀다', async ($, on) => {
  const values = fakeState(on, { queue: QUEUE })
  const fills: string[] = []
  on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
  on('prompt.fill', (_, e) => {
    fills.push(e.text)

    return { isFilled: true }
  })

  const ui = await $.ui.mount({ ...BAND, surface: 'terminal' })
  await ui.press({ key: 'edit-b' })

  expect(fills).toEqual(['second message'])
  expect(values.queue).toEqual([QUEUE[0]])
  await ui.unmount()
})

test('Send now는 돌고 있는 turn을 끊고 그 메시지를 보낸다', async ($, on) => {
  const values = fakeState(on, { queue: QUEUE, runningTurnId: 'turn-1' })
  const aborted: string[] = []
  const sent: string[] = []
  on('turn.abort', (_, e) => {
    aborted.push(e.turnId)

    return { value: undefined }
  })
  on('prompt.submit', (_, e) => {
    sent.push(e.text)
    expect(e.origin).toEqual({ kind: 'plugin', name: PLUGIN, asUser: true })

    return { text: e.text }
  })

  const ui = await $.ui.mount({ ...BAND, surface: 'desktop' })
  await ui.press({ key: 'send-b' })

  expect(aborted).toEqual(['turn-1'])
  expect(sent).toEqual(['second message'])
  expect(values.queue).toEqual([QUEUE[0]])
  await ui.unmount()
})

// 메인 turn 끝을 엔진처럼 올린다. 답변은 테스트 hook이 대신한다.
async function completeTurn($: Engine, reason: 'answer' | 'aborted' | 'error') {
  await $.turn.complete({
    answer: '',
    durationMs: 1,
    isAborted: reason === 'aborted',
    turnId: 'turn-1',
    reason,
  })
}

for (const reason of ['answer', 'aborted', 'error'] as const) {
  test(`turn이 ${reason}로 끝나면 ${reason === 'answer' ? '첫 메시지를 보낸다' : '대기열을 그대로 둔다'}`, async ($, on) => {
    const values = fakeState(on, { queue: QUEUE, runningTurnId: 'turn-1' })
    const sent: string[] = []
    on('turn.complete', () => ({ text: '' }))
    on('prompt.submit', (_, e) => {
      sent.push(e.text)

      return { text: e.text }
    })

    await completeTurn($, reason)
    // answer면 runningTurnId 비우기와 take, 두 번 쓴다. 나머지는 runningTurnId만 쓴다.
    await waitFor(() => (reason === 'answer' ? sent.length === 1 : values.runningTurnId === null))

    expect(sent).toEqual(reason === 'answer' ? ['first message'] : [])
    expect(values.queue).toEqual(reason === 'answer' ? [QUEUE[1]] : QUEUE)
    expect(values.runningTurnId).toBe(null)
  })
}

test('보낸 메시지가 막히면 대기열 맨 앞에 되돌린다', async ($, on) => {
  const values = fakeState(on, { queue: QUEUE, runningTurnId: 'turn-1' })
  on('turn.complete', () => ({ text: '' }))

  let drops = 0
  on('prompt.submit', () => {
    drops += 1

    return { drop: 'blocked' }
  })
  await completeTurn($, 'answer')
  await waitFor(() => drops === 1 && (values.queue as unknown[]).length === 2)

  expect(values.queue).toEqual(QUEUE)
})

// 일하는 중에 입력창에서 Enter를 누른 것처럼 prompt.submit을 올린다.
async function typeMidTurn($: Engine, text: string) {
  return $.prompt.submit({ text, turnId: 'turn-1', wait: false, origin: { kind: 'composer' } })
}

// 입력창이 읽을 때마다 drafts 순서대로 보인다. 마지막 값은 계속 유지된다.
const CASES = [
  { name: '바로 되돌아오면 비운다', drafts: ['third message'], fills: [''] },
  { name: '늦게 되돌아와도 비운다', drafts: ['', '', 'third message'], fills: [''] },
  { name: '다른 글을 쓰고 있으면 그대로 둔다', drafts: ['typed after enter'], fills: [] },
]

for (const c of CASES) {
  test(`대기열에 넣은 뒤 입력창이 ${c.name}`, async ($, on) => {
    const values = fakeState(on, { queue: [], runningTurnId: 'turn-1' })
    const fills: string[] = []
    let reads = 0
    on('prompt.read', () => {
      const text = c.drafts[Math.min(reads, c.drafts.length - 1)]
      reads += 1

      return { value: { text, cursor: 0 } }
    })
    on('prompt.fill', (_, e) => (fills.push(e.text), { isFilled: true }))
    on('clock.now', () => ({ value: 1 }))
    on('clock.sleep', () => ({ value: undefined }))

    const result = await typeMidTurn($, 'third message')
    await waitFor(() => (values.queue as unknown[]).length === 1)
    // 비우기가 고장 나도 멈추지 않게 최대 1초만 기다린다.
    for (let i = 0; i < 100 && (reads < c.drafts.length || fills.length < c.fills.length); i += 1) {
      await new Promise(wake => setTimeout(wake, 10))
    }

    expect(result).toEqual({ drop: 'Queued. Use Send now, Edit or Cancel above the prompt.' })
    expect(fills).toEqual(c.fills)
  })
}
