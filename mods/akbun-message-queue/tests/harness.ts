import type { test } from 'claude-code/testing'

export type On = Parameters<Extract<Parameters<typeof test>[1], (...args: never[]) => unknown>>[1]

// void로 띄운 전송이 끝날 때까지 기다리는 데 쓴다. state.set이 올 때마다 깨운다.
const setWaiters: Array<() => void> = []

export async function waitFor(isDone: () => boolean) {
  while (!isDone()) {
    await new Promise<void>(wake => setWaiters.push(wake))
  }
}

// 엔진 대신 $.state를 메모리로 답한다. 테스트가 값을 심고 읽어 본다.
export function fakeState(on: On, seed: Record<string, unknown>) {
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
