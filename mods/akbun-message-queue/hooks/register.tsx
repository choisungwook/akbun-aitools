import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { QueuedMessage } from '../types'

const queue = atom({ plugin: 'akbun-message-queue', key: 'queue' } as const, [] as QueuedMessage[])
const runningTurnId = atom(
  { plugin: 'akbun-message-queue', key: 'runningTurnId' } as const,
  null as string | null,
)

const QUEUED_NOTICE = 'Queued. Use Send now, Edit or Cancel above the prompt.'

// 버튼 사이 칸 수. 마우스로 누르기 쉽게 넓게 둔다.
const BUTTON_GAP = 3

// 대기열에서 id에 해당하는 메시지를 빼고 그 메시지를 돌려준다.
async function take($: EngineInterface, id: string) {
  let taken: QueuedMessage | undefined
  await update($, queue, items => {
    taken = (items ?? []).find(item => item.id === id)

    return (items ?? []).filter(item => item.id !== id)
  })

  return taken
}

// 사용자가 쓴 말 그대로(asUser) 보낸다. 다른 hook이 막거나 실패하면 대기열 맨 앞에 되돌린다.
async function send($: EngineInterface, item: QueuedMessage) {
  const result = await $.prompt
    .submit({ text: item.text, asUser: true })
    .catch(() => ({ drop: 'submit failed' }))

  if (result.drop !== undefined) {
    await update($, queue, items => [item, ...(items ?? []).filter(other => other.id !== item.id)])
  }
}

export const register: Register = on => {
  on('turn.start', async ($, e, next) => {
    if (e.agentId === undefined) {
      await update($, runningTurnId, () => e.turnId)
    }

    return next(e)
  })

  // Claude가 일하는 중에 사용자가 입력창에서 보낸 텍스트 메시지만 가로챈다.
  // 슬래시 명령, 첨부가 있는 메시지, 다른 세션·알림·plugin이 보낸 메시지는 그대로 보낸다.
  on('prompt.submit', async ($, e, next) => {
    const isTypedMidTurn =
      e.turnId !== undefined &&
      e.origin.kind === 'composer' &&
      e.command === undefined &&
      e.isMeta === undefined &&
      e.attachments === undefined &&
      e.text.trim() !== ''

    if (!isTypedMidTurn) {
      return next(e)
    }

    const id = `${await $.clock.now()}-${Math.random().toString(36).slice(2, 8)}`
    await update($, queue, items => [...(items ?? []), { id, text: e.text }])

    // 넣는 사이에 turn이 이미 끝났으면 기다릴 turn이 없으니 바로 보낸다.
    if ((await read($, runningTurnId)) === null) {
      const item = await take($, id)

      if (item !== undefined) {
        void send($, item)
      }
    }

    return { drop: QUEUED_NOTICE }
  })

  // 메인 turn이 답변으로 끝나면(reason 'answer') 대기열의 첫 메시지를 보낸다.
  // Stop으로 끊었거나 오류·거절로 끝났으면 대기열을 그대로 둔다.
  on('turn.complete', async ($, e, next) => {
    const result = await next(e)

    if (e.agentId !== undefined) {
      return result
    }

    await update($, runningTurnId, () => null)

    if (e.reason !== 'answer') {
      return result
    }

    const [first] = await read($, queue)
    const item = first === undefined ? undefined : await take($, first.id)

    if (item !== undefined) {
      void send($, item)
    }

    return result
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const items = await read($, queue)

    if (items.length === 0 || e.props.hasSurvey) {
      return next(e)
    }

    const { Box, Button, Text } = $.ui.resolve(e)

    const sendNow = async (id: string) => {
      const item = await take($, id)

      if (item === undefined) {
        return
      }

      const turnId = await read($, runningTurnId)

      if (turnId !== null) {
        // turn이 이미 끝났으면 abort가 거절된다. 그래도 메시지는 보낸다.
        await $.turn.abort({ turnId }).catch(() => undefined)
      }

      await send($, item)
    }

    const edit = async (id: string) => {
      const item = await take($, id)

      if (item === undefined) {
        return
      }

      const draft = await $.prompt.read()
      const text = draft.text === '' ? item.text : `${draft.text}\n${item.text}`
      await $.prompt.fill({ text, mode: 'replace' })
    }

    const cancel = async (id: string) => {
      await take($, id)
    }

    return (
      <Box flexDirection="column">
        <Text dimColor>Queued messages ({items.length})</Text>
        {items.map(item => (
          <Box key={item.id} flexDirection="row" columnGap={BUTTON_GAP}>
            <Box flexGrow={1} flexShrink={1}>
              <Text wrap="truncate-end">{item.text.replace(/\s+/g, ' ')}</Text>
            </Box>
            <Button
              key={`send-${item.id}`}
              label="Send now"
              variant="primary"
              onPress={() => sendNow(item.id)}
            />
            <Button key={`edit-${item.id}`} label="Edit" onPress={() => edit(item.id)} />
            <Button
              key={`cancel-${item.id}`}
              label="Cancel"
              dimColor
              onPress={() => cancel(item.id)}
            />
          </Box>
        ))}
      </Box>
    )
  })
}
