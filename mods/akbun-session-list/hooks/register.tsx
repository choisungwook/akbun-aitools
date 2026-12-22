import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { MenuMode, MuxKind, SessionRow } from '../types'
import { detachPane, detectMux, muxKind, splitRun } from './mux'
import type { Direction, MuxResult } from './mux'
import { SESSION_ID, cleanTitle, formatAge, scanSessions, sessionDir, transcriptOf } from './sessions'
import type { Labels } from './sessions'

const PANE = 'session-list'
const PANE_OPTIONS = { id: PANE, title: 'Sessions', rows: 24, columns: 48 } as const
const REFRESH_MS = 15_000
const LABELS_KEY = 'labels'
// 다른 패널에서 실행 중일 수 있는 세션을 가르는 기준. 이 시간 안에 기록된 세션은 열거나 지우지 않는다
const ACTIVE_MS = 120_000

const sessions = atom({ plugin: 'akbun-session-list', key: 'sessions' } as const, [], { shape: 'sessions-1' })
const view = atom({ plugin: 'akbun-session-list', key: 'view' } as const, { selectedId: null, menu: null }, { shape: 'view-1' })
const mux = atom({ plugin: 'akbun-session-list', key: 'mux' } as const, 'none', { shape: 'mux-1' })

async function readLabels($: EngineInterface): Promise<Labels> {
  const stored = await $.store.get(LABELS_KEY).catch(() => undefined)
  if (typeof stored !== 'object' || stored === null || Array.isArray(stored)) return {}
  return Object.fromEntries(Object.entries(stored).filter((entry): entry is [string, string] => typeof entry[1] === 'string'))
}

async function refresh($: EngineInterface) {
  const rows = await scanSessions($, await readLabels($))
  const previous = await read($, sessions)
  if (JSON.stringify(previous) !== JSON.stringify(rows)) await update($, sessions, () => rows)
  const kind = muxKind(await detectMux($))
  if ((await read($, mux)) !== kind) await update($, mux, () => kind)
}

const refreshInBackground = ($: EngineInterface) => void refresh($).catch(() => undefined)

const setView = ($: EngineInterface, selectedId: string | null, menu: MenuMode | null) => update($, view, () => ({ selectedId, menu }))

async function selected($: EngineInterface): Promise<SessionRow | undefined> {
  const { selectedId } = await read($, view)
  return (await read($, sessions)).find(row => row.id === selectedId)
}

function report($: EngineInterface, result: MuxResult, done: string) {
  $.ui.toast(result.isDone ? done : `실패: ${result.reason}`)
}

// 목록은 15초마다 읽은 값이라, 열거나 지우기 직전에 파일의 수정 시각을 다시 읽어 판단한다
async function isRecentlyActive($: EngineInterface, row: SessionRow) {
  const dir = sessionDir((await $.session.info()).transcriptPath)
  const stat = dir === null ? undefined : await $.fs.stat(transcriptOf(dir, row.id)).catch(() => undefined)
  return Date.now() - Math.max(row.mtimeMs, stat?.mtimeMs ?? 0) < ACTIVE_MS
}

async function openHere($: EngineInterface, row: SessionRow) {
  if (await isRecentlyActive($, row)) {
    $.ui.toast('방금까지 기록된 세션입니다. 다른 패널에서 실행 중일 수 있어 열지 않습니다')
    return
  }
  const loaded = await $.session.load({ id: row.id })
  if (loaded.skip !== undefined) $.ui.toast(`열지 못함: ${loaded.skip}`)
  await setView($, row.id, null)
  await refresh($)
}

async function openInSplit($: EngineInterface, row: SessionRow | null, direction: Direction) {
  const command = row ? ['claude', '--resume', row.id] : ['claude']
  const detected = await detectMux($)
  if (detected.kind === 'none') {
    const copied = await $.ui.copy({ text: command.join(' ') })
    $.ui.toast(`herdr·tmux 밖이라 패널을 나눌 수 없습니다.${copied.isCopied ? ' 실행 명령을 복사했습니다' : ''}`)
    return
  }
  report($, await splitRun($, detected, direction, command, await $.session.cwd()), row ? `새 패널에서 열었습니다: ${row.title}` : '새 패널에서 새 세션을 열었습니다')
}

async function rename($: EngineInterface, row: SessionRow, name: string) {
  const labels = await readLabels($)
  const title = cleanTitle(name)
  if (title === '') delete labels[row.id]
  else labels[row.id] = title
  await $.store.set(LABELS_KEY, labels)
  await setView($, row.id, null)
  await refresh($)
}

async function remove($: EngineInterface, row: SessionRow) {
  const dir = sessionDir((await $.session.info()).transcriptPath)
  // 현재 세션과 ID 모양이 아닌 이름은 지우지 않는다
  if (dir === null || row.isCurrent || !SESSION_ID.test(row.id) || row.id === (await $.session.id())) {
    $.ui.toast('이 세션은 삭제할 수 없습니다')
    return
  }
  if (await isRecentlyActive($, row)) {
    $.ui.toast('방금까지 기록된 세션입니다. 다른 패널에서 실행 중일 수 있어 삭제하지 않습니다')
    await setView($, row.id, null)
    return
  }
  try {
    await $.fs.remove(transcriptOf(dir, row.id))
    const labels = await readLabels($)
    if (row.id in labels) {
      delete labels[row.id]
      await $.store.set(LABELS_KEY, labels)
    }
    $.ui.toast(`삭제했습니다: ${row.title}`)
  } catch (error) {
    $.ui.toast(`삭제 실패: ${error instanceof Error ? error.message.slice(0, 120) : String(error)}`)
  }
  await setView($, null, null)
  await refresh($)
}

async function copyCommand($: EngineInterface, row: SessionRow) {
  const copied = await $.ui.copy({ text: `claude --resume ${row.id}` })
  $.ui.toast(copied.isCopied ? '실행 명령을 복사했습니다' : '복사하지 못했습니다')
}

async function detach($: EngineInterface) {
  report($, await detachPane($, await detectMux($)), '현재 패널을 새 탭으로 분리했습니다')
}

type Action = { key: string; hotkey: string; label: string }

const CLOSE: Action = { key: 'act:close', hotkey: 'q', label: '닫기' }
const CANCEL: Action = { key: 'act:cancel', hotkey: 'q', label: '취소' }

// 메뉴 한 줄이 Action 하나다. 버튼과, 목록이 키를 쥐고 있을 때 넘겨받은 키가 같은 표를 쓴다
function menuActions(row: SessionRow, menu: MenuMode, kind: MuxKind): Action[] {
  if (menu === 'rename') return [CANCEL]
  if (menu === 'delete') return [{ key: 'act:delete-confirm', hotkey: 'y', label: '삭제 확정' }, CANCEL]
  const forOthers: Action[] = [
    { key: 'act:open', hotkey: 'o', label: '이 창에서 열기' },
    { key: 'act:split-right', hotkey: 's', label: '오른쪽 패널에서 열기' },
    { key: 'act:split-down', hotkey: 'v', label: '아래 패널에서 열기' },
  ]
  const forCurrent: Action[] = kind === 'none' ? [] : [{ key: 'act:detach', hotkey: 't', label: '이 패널을 새 탭으로 분리' }]
  return [
    ...(row.isCurrent ? forCurrent : forOthers),
    { key: 'act:rename', hotkey: 'e', label: '이름 변경' },
    { key: 'act:copy', hotkey: 'c', label: '실행 명령 복사' },
    ...(row.isCurrent ? [] : [{ key: 'act:delete', hotkey: 'x', label: '삭제' }]),
    CLOSE,
  ]
}

async function runAction($: EngineInterface, key: string, row: SessionRow) {
  if (key === 'act:open') return openHere($, row)
  if (key === 'act:split-right') return openInSplit($, row, 'right')
  if (key === 'act:split-down') return openInSplit($, row, 'down')
  if (key === 'act:detach') return detach($)
  if (key === 'act:rename') return setView($, row.id, 'rename')
  if (key === 'act:copy') return copyCommand($, row)
  if (key === 'act:delete') return setView($, row.id, 'delete')
  if (key === 'act:delete-confirm') return remove($, row)
  return setView($, row.id, null)
}

// 버튼과 키에서 띄운 동작이 실패해도 hook이 깨지지 않게 알림으로 바꾼다
const guard = ($: EngineInterface, work: Promise<unknown>) =>
  work.catch((error: unknown) => $.ui.toast(`실패: ${error instanceof Error ? error.message.slice(0, 120) : String(error)}`))

async function move($: EngineInterface, step: number) {
  const rows = await read($, sessions)
  const { selectedId } = await read($, view)
  const index = rows.findIndex(row => row.id === selectedId)
  const next = rows[Math.min(rows.length - 1, Math.max(0, index + step))]
  if (next) await setView($, next.id, null)
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const result = await next(e)
    if (!e.isInteractive) return result

    await $.command.register({ name: 'session-list', description: '세션 목록 pane 열기. 세션을 오른쪽 클릭하면 메뉴가 열립니다' })
    refreshInBackground($)
    $.clock.every(REFRESH_MS, () => refreshInBackground($))
    void $.ui.open(PANE_OPTIONS).catch(() => undefined)

    return result
  })

  on('command.run', { command: 'session-list' }, async $ => {
    await refresh($)
    await $.ui.open(PANE_OPTIONS)

    return { text: 'Sessions pane opened.' }
  })

  // 터미널 목록(rows.tsx)이 보낸 클릭·키. 왼쪽 클릭은 선택, 오른쪽 클릭은 메뉴.
  // 목록은 클릭한 뒤 키를 쥐고 있으므로 메뉴 단축키도 여기서 받아 같은 동작을 실행한다
  on('ui.message', async ($, e, next) => {
    const data = e.data as { kind?: unknown; id?: unknown; key?: unknown } | null
    const rows = await read($, sessions)
    const row = rows.find(one => one.id === data?.id)
    if (row && (data?.kind === 'select' || data?.kind === 'menu')) await setView($, row.id, data.kind === 'menu' ? 'actions' : null)
    if (data?.kind === 'key') {
      const { menu } = await read($, view)
      const chosen = await selected($)
      const action = chosen && menu ? menuActions(chosen, menu, await read($, mux)).find(one => one.hotkey === data.key) : undefined
      if (chosen && action) await guard($, runAction($, action.key, chosen))
    }

    return next(e)
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const elements = $.ui.resolve(e)
    const { Box, Button, Input, Text } = elements
    const rows = await read($, sessions)
    const { selectedId, menu } = await read($, view)
    const kind = await read($, mux)
    const chosen = rows.find(row => row.id === selectedId)
    const now = Date.now()
    const press = (action: Action) => async () => {
      const row = await selected($)
      if (row) await guard($, runAction($, action.key, row))
    }

    return (
      <Box flexDirection="column">
        <Box flexDirection="row" gap={1}>
          <Text bold>세션 {rows.length}개</Text>
          <Button key="refresh" hotkey="r" onPress={() => refreshInBackground($)}>새로고침</Button>
          <Button key="new-split" hotkey="n" onPress={() => guard($, openInSplit($, null, 'right'))}>새 세션 패널</Button>
        </Box>
        {chosen && menu !== null && (
          <Box flexDirection="column" borderStyle="round" paddingX={1}>
            <Text bold wrap="truncate-end" color={menu === 'delete' ? 'red' : undefined}>{menu === 'delete' ? '삭제: ' : ''}{chosen.title}</Text>
            {menu === 'actions' && <Text dimColor>{chosen.id}</Text>}
            {menu === 'delete' && <Text dimColor>대화 기록 파일을 지우며 되돌릴 수 없습니다</Text>}
            {menu === 'rename' && <Text dimColor>비워서 저장하면 원래 제목으로 돌아갑니다</Text>}
            {menu === 'rename' && (
              <Input key="rename" label="이름" placeholder={chosen.title} submitLabel="저장" autoFocus onSubmit={value => void guard($, rename($, chosen, value))} />
            )}
            {menuActions(chosen, menu, kind).map(action => (
              <Button key={action.key} hotkey={action.hotkey} onPress={press(action)}>{action.label}</Button>
            ))}
          </Box>
        )}
        {rows.length === 0 && <Text dimColor>저장된 세션 없음</Text>}
        {'Client' in elements && e.surface === 'terminal' ? (
          rows.length > 0 && (
            <elements.Client
              key="rows"
              module="./rows.tsx"
              width="100%"
              height={rows.length}
              props={{ rows: rows.map(row => ({ id: row.id, title: row.title, age: formatAge(row.mtimeMs, now), isCurrent: row.isCurrent })), selectedId }}
            />
          )
        ) : (
          rows.map(row => (
            <Button key={`row:${row.id}`} onPress={() => guard($, setView($, row.id, 'actions'))}>
              {row.isCurrent ? '● ' : ''}{row.title} <Text dimColor>{formatAge(row.mtimeMs, now)}</Text>
            </Button>
          ))
        )}
        {e.surface === 'terminal' && rows.length > 0 && menu === null && (
          <Box flexDirection="row" gap={1}>
            <Button key="up" hotkey="k" onPress={() => guard($, move($, -1))}>↑</Button>
            <Button key="down" hotkey="j" onPress={() => guard($, move($, 1))}>↓</Button>
            <Button key="menu" hotkey="m" onPress={async () => { const row = await selected($); if (row) await setView($, row.id, 'actions') }}>메뉴</Button>
            <Text dimColor>오른쪽 클릭: 메뉴</Text>
          </Box>
        )}
      </Box>
    )
  })
}
