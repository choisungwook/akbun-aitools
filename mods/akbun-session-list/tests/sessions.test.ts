import { expect, test } from 'claude-code/testing'

import { cleanTitle, formatAge, parseTail, pickTitle, sessionDir } from '../hooks/sessions'

// transcript 끝부분. 첫 줄은 64 KiB 경계에서 잘린 줄이다
const TAIL = [
  'tle","aiTitle":"잘린 줄"}',
  '{"type":"ai-title","aiTitle":"첫 제목","sessionId":"s"}',
  '{"type":"last-prompt","lastPrompt":"마지막\\n프롬프트","leafUuid":"u","sessionId":"s"}',
  '{"type":"user","message":{"content":"\\"ai-title\\" 라는 글자가 든 본문"}}',
  '{"type":"ai-title","aiTitle":"나중 제목","sessionId":"s"}',
  '',
].join('\n')

test('종류별로 마지막 제목 레코드를 고르고 잘린 줄은 건너뛴다', async () => {
  expect(parseTail(TAIL)).toEqual({ aiTitle: '나중 제목', lastPrompt: '마지막\n프롬프트' })
  expect(parseTail('')).toEqual({})
})

test('제목 우선순위는 붙인 이름, /rename 이름, 자동 제목, 마지막 프롬프트, ID 순이다', async () => {
  const id = 'abcdef12-0000-0000-0000-000000000000'
  const tail = { customTitle: '직접 지은 이름', aiTitle: '자동 제목', lastPrompt: '프롬프트' }
  expect(pickTitle(id, '내 이름', tail)).toBe('내 이름')
  expect(pickTitle(id, undefined, tail)).toBe('직접 지은 이름')
  expect(pickTitle(id, '  ', { aiTitle: '자동 제목', lastPrompt: '프롬프트' })).toBe('자동 제목')
  expect(pickTitle(id, undefined, { lastPrompt: '줄\n바꿈' })).toBe('줄 바꿈')
  expect(pickTitle(id, undefined, {})).toBe('abcdef12')
})

test('제목은 제어 문자를 지우고 80자에서 자른다', async () => {
  expect(cleanTitle('\u001b[31m빨강\t탭')).toBe('[31m빨강 탭')
  expect(cleanTitle('가'.repeat(100)).length).toBe(80)
})

test('transcript 경로에서 세션 폴더를 구한다', async () => {
  expect(sessionDir('/home/u/.claude/projects/-p/abc.jsonl')).toBe('/home/u/.claude/projects/-p')
  expect(sessionDir('C:\\Users\\u\\.claude\\projects\\p\\abc.jsonl')).toBe('C:\\Users\\u\\.claude\\projects\\p')
  expect(sessionDir('abc.jsonl')).toBe(null)
})

test('수정 시각을 분, 시간, 일 단위로 표시한다', async () => {
  const now = 1_000_000_000
  expect(formatAge(now - 59_000, now)).toBe('방금')
  expect(formatAge(now - 60_000, now)).toBe('1분')
  expect(formatAge(now - 59 * 60_000, now)).toBe('59분')
  expect(formatAge(now - 60 * 60_000, now)).toBe('1시간')
  expect(formatAge(now - 24 * 60 * 60_000, now)).toBe('1일')
  expect(formatAge(now + 5_000, now)).toBe('방금')
})
