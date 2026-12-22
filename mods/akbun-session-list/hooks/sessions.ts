import type { EngineInterface } from 'claude-code'

import type { SessionRow } from '../types'

export const SESSION_ID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
const MAX_SESSIONS = 30
const TAIL_BYTES = 65536
const MAX_TITLE_CHARS = 80

export type Labels = Record<string, string>
export type TailTitles = { customTitle?: string; aiTitle?: string; lastPrompt?: string }

// 제목에 줄바꿈·제어 문자가 있으면 한 줄 목록이 깨진다
export const cleanTitle = (text: string) =>
  text
    .replace(/[\u0000-\u001f\u007f]+/g, ' ')
    .trim()
    .slice(0, MAX_TITLE_CHARS)

// transcript 끝부분에서 종류별로 마지막 제목 레코드를 고른다. 잘린 첫 줄처럼 JSON이 아닌 줄은 건너뛴다
export function parseTail(text: string): TailTitles {
  const found: TailTitles = {}
  for (const line of text.split('\n')) {
    if (!line.includes('title"') && !line.includes('"last-prompt"')) continue
    let record: Record<string, unknown>
    try {
      record = JSON.parse(line) as Record<string, unknown>
    } catch {
      continue
    }
    if (record.type === 'custom-title' && typeof record.customTitle === 'string') found.customTitle = record.customTitle
    if (record.type === 'ai-title' && typeof record.aiTitle === 'string') found.aiTitle = record.aiTitle
    if (record.type === 'last-prompt' && typeof record.lastPrompt === 'string') found.lastPrompt = record.lastPrompt
  }
  return found
}

// 우선순위: 이 mod에서 붙인 이름 > /rename 이름 > 자동 제목 > 마지막 프롬프트 > ID 앞 8자
export function pickTitle(id: string, label: string | undefined, tail: TailTitles) {
  const candidates = [label, tail.customTitle, tail.aiTitle, tail.lastPrompt]
  for (const candidate of candidates) {
    const title = cleanTitle(candidate ?? '')
    if (title !== '') return title
  }
  return id.slice(0, 8)
}

export function sessionDir(transcriptPath: string) {
  const cut = Math.max(transcriptPath.lastIndexOf('/'), transcriptPath.lastIndexOf('\\'))
  return cut <= 0 ? null : transcriptPath.slice(0, cut)
}

export const transcriptOf = (dir: string, id: string) => `${dir}/${id}.jsonl`

// 바뀌지 않은 transcript는 다시 읽지 않는다
const tailCache = new Map<string, { stamp: string; tail: TailTitles }>()

async function readTail($: EngineInterface, path: string, size: number, mtimeMs: number) {
  const stamp = `${size}:${mtimeMs}`
  const cached = tailCache.get(path)
  if (cached?.stamp === stamp) return cached.tail
  const offset = Math.max(0, size - TAIL_BYTES)
  const text = await $.fs.read(path, { offset, length: size - offset }).catch(() => null)
  // 읽지 못한 파일은 다음 갱신 때 다시 읽는다
  if (text === null) return {}
  const tail = parseTail(text)
  tailCache.set(path, { stamp, tail })
  return tail
}

export async function scanSessions($: EngineInterface, labels: Labels): Promise<SessionRow[]> {
  const dir = sessionDir((await $.session.info()).transcriptPath)
  if (dir === null) return []
  const currentId = await $.session.id()
  const entries = await $.fs.list(dir).catch(() => [])
  const files = entries
    .filter(entry => entry.kind === 'file' && entry.name.endsWith('.jsonl') && SESSION_ID.test(entry.name.slice(0, -'.jsonl'.length)))
    .sort((a, b) => b.mtimeMs - a.mtimeMs)
    .slice(0, MAX_SESSIONS)

  return Promise.all(
    files.map(async file => {
      const id = file.name.slice(0, -'.jsonl'.length)
      const tail = await readTail($, `${dir}/${file.name}`, file.size, file.mtimeMs)
      return { id, title: pickTitle(id, labels[id], tail), mtimeMs: file.mtimeMs, isCurrent: id === currentId }
    }),
  )
}

export function formatAge(mtimeMs: number, now: number) {
  const minutes = Math.max(0, Math.floor((now - mtimeMs) / 60_000))
  if (minutes < 1) return '방금'
  if (minutes < 60) return `${minutes}분`
  if (minutes < 60 * 24) return `${Math.floor(minutes / 60)}시간`
  return `${Math.floor(minutes / (60 * 24))}일`
}
