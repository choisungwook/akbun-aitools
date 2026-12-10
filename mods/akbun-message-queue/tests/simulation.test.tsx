import { expect, test } from 'claude-code/testing'

import { fakeState } from './harness'

// 결정론적 시뮬레이션. seed 하나가 사건 순서 하나를 정하므로 실패한 seed를 그대로 다시 돌릴 수 있다.
// 사건마다 mod의 대기열·전송 기록을 아래 모델(가장 단순한 구현)과 비교한다.
// 성질: 일하는 중에 친 메시지는 사라지지 않고, 두 번 보내지지 않고, 친 순서대로 보내진다.

const SEEDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
const STEPS = 24

function random(seed: number) {
  let state = seed >>> 0

  return () => {
    state = (state + 0x6d2b79f5) >>> 0
    let mixed = Math.imul(state ^ (state >>> 15), state | 1)
    mixed ^= mixed + Math.imul(mixed ^ (mixed >>> 7), mixed | 61)

    return ((mixed ^ (mixed >>> 14)) >>> 0) / 4294967296
  }
}

type Model = { queue: string[]; sent: string[]; isRunning: boolean }

for (const seed of SEEDS) {
  test(`시뮬레이션 seed ${seed}: 메시지는 사라지지 않고 한 번만, 친 순서대로 보내진다`, async ($, on) => {
    const values = fakeState(on, { queue: [], runningTurnId: 'turn-1' })
    const model: Model = { queue: [], sent: [], isRunning: true }
    const sent: string[] = []
    const next = random(seed)
    let isNextSendBlocked = false
    let activity = 0
    let now = 0

    on('turn.complete', () => ({ text: '' }))
    on('clock.now', () => ({ value: (now += 1) }))
    on('clock.sleep', () => ((activity += 1), { value: undefined }))
    on('prompt.read', () => ({ value: { text: '', cursor: 0 } }))
    on('prompt.fill', () => ({ isFilled: true }))
    on('prompt.submit', (_, e) => {
      activity += 1

      if (isNextSendBlocked) {
        isNextSendBlocked = false

        return { drop: 'blocked' }
      }

      sent.push(e.text)

      return { text: e.text }
    })

    // void로 띄운 전송과 입력창 비우기가 모두 끝날 때까지 기다린다.
    const settle = async () => {
      for (let quiet = 0; quiet < 3; ) {
        const before = `${activity}:${sent.length}:${JSON.stringify(values)}`
        await new Promise(wake => setTimeout(wake, 2))
        quiet = before === `${activity}:${sent.length}:${JSON.stringify(values)}` ? quiet + 1 : 0
      }
    }

    for (let step = 0; step < STEPS; step += 1) {
      const roll = next()

      if (!model.isRunning) {
        values.runningTurnId = 'turn-1'
        model.isRunning = true
      } else if (roll < 0.55) {
        const text = `message ${step}`
        await $.prompt.submit({ text, turnId: 'turn-1', wait: false, origin: { kind: 'composer' } })
        model.queue.push(text)
      } else {
        const reason = roll < 0.8 ? 'answer' : roll < 0.9 ? 'aborted' : 'error'
        isNextSendBlocked = reason === 'answer' && next() < 0.3
        const first = model.queue[0]

        if (reason === 'answer' && first !== undefined && !isNextSendBlocked) {
          model.queue.shift()
          model.sent.push(first)
        }

        model.isRunning = false
        await $.turn.complete({ answer: '', durationMs: 1, isAborted: reason === 'aborted', turnId: 'turn-1', reason })
      }

      await settle()
      isNextSendBlocked = false

      const queued = (values.queue as Array<{ text: string }>).map(item => item.text)
      expect({ step, queued, sent }).toEqual({ step, queued: model.queue, sent: model.sent })
      expect(values.runningTurnId).toBe(model.isRunning ? 'turn-1' : null)
    }
  })
}
