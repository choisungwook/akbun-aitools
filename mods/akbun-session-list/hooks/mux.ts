import type { EngineInterface } from 'claude-code'

import type { MuxKind } from '../types'

export type Direction = 'right' | 'down'
export type Mux = { kind: 'herdr'; bin: string; paneId: string } | { kind: 'tmux'; paneId?: string } | { kind: 'none' }
export type MuxResult = { isDone: true } | { isDone: false; reason: string }

const TIMEOUT = { timeoutMs: 10_000 }

// herdr는 pane마다 HERDR_ENV=1과 HERDR_PANE_ID를, tmux는 TMUX와 TMUX_PANE을 넣는다
export async function detectMux($: EngineInterface): Promise<Mux> {
  const herdrPane = await $.env.get('HERDR_PANE_ID')
  if ((await $.env.get('HERDR_ENV')) === '1' && herdrPane) {
    return { kind: 'herdr', bin: (await $.env.get('HERDR_BIN_PATH')) || 'herdr', paneId: herdrPane }
  }
  if (await $.env.get('TMUX')) return { kind: 'tmux', paneId: (await $.env.get('TMUX_PANE')) || undefined }
  return { kind: 'none' }
}

export const muxKind = (mux: Mux): MuxKind => mux.kind

async function run($: EngineInterface, argv: string[]): Promise<{ isDone: true; stdout: string } | { isDone: false; reason: string }> {
  try {
    const { exitCode, stdout, stderr } = await $.process.run(argv, TIMEOUT)
    if (exitCode === 0) return { isDone: true, stdout }
    return { isDone: false, reason: (stderr || stdout).trim().slice(0, 200) || `exit ${exitCode}` }
  } catch (error) {
    return { isDone: false, reason: error instanceof Error ? error.message.slice(0, 200) : String(error) }
  }
}

function newPaneId(stdout: string) {
  try {
    const id = (JSON.parse(stdout) as { result?: { pane?: { pane_id?: unknown } } }).result?.pane?.pane_id
    return typeof id === 'string' ? id : null
  } catch {
    return null
  }
}

// 현재 pane을 나누고 새 pane에서 command를 실행한다. command의 인자는 공백·따옴표가 없는 값만 받는다
export async function splitRun($: EngineInterface, mux: Mux, direction: Direction, command: string[], cwd: string): Promise<MuxResult> {
  if (command.some(part => !/^[\w./:-]+$/.test(part))) return { isDone: false, reason: '실행할 명령에 허용하지 않는 문자가 있습니다' }
  if (mux.kind === 'herdr') {
    const split = await run($, [mux.bin, 'pane', 'split', mux.paneId, '--direction', direction, '--cwd', cwd, '--focus'])
    if (!split.isDone) return split
    const paneId = newPaneId(split.stdout)
    if (paneId === null) return { isDone: false, reason: 'herdr가 새 pane ID를 돌려주지 않았습니다' }
    const started = await run($, [mux.bin, 'pane', 'run', paneId, command.join(' ')])
    return started.isDone ? { isDone: true } : started
  }
  if (mux.kind === 'tmux') {
    const target = mux.paneId ? ['-t', mux.paneId] : []
    const split = await run($, ['tmux', 'split-window', direction === 'right' ? '-h' : '-v', ...target, '-c', cwd, ...command])
    return split.isDone ? { isDone: true } : split
  }
  return { isDone: false, reason: 'herdr나 tmux 안에서만 패널을 나눌 수 있습니다' }
}

// 현재 pane을 떼어 새 탭(tmux는 새 window)으로 옮긴다
export async function detachPane($: EngineInterface, mux: Mux): Promise<MuxResult> {
  if (mux.kind === 'herdr') {
    const moved = await run($, [mux.bin, 'pane', 'move', mux.paneId, '--new-tab'])
    return moved.isDone ? { isDone: true } : moved
  }
  if (mux.kind === 'tmux') {
    const moved = await run($, ['tmux', 'break-pane', ...(mux.paneId ? ['-s', mux.paneId] : [])])
    return moved.isDone ? { isDone: true } : moved
  }
  return { isDone: false, reason: 'herdr나 tmux 안에서만 패널을 뗄 수 있습니다' }
}
