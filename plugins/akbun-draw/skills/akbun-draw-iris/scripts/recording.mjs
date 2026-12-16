export const fps = 30

function milliseconds(seconds) {
  const [digits, exponent = 0] = String(seconds).split('e')
  return Number(digits + 'e' + (Number(exponent) + 3))
}

export function size(values) {
  const dimensions = values.map(Number)
  if (dimensions.length !== 2 || !dimensions.every((n) => Number.isInteger(n) && n >= 240 && n % 2 === 0))
    throw Error('가로와 세로는 240 이상의 짝수 픽셀로 지정하세요.')
  return dimensions
}

export function recording({ seconds, chapters = [] }) {
  if (!Number.isFinite(seconds) || seconds <= 0) throw Error('총 시간을 양수로 지정하세요.')
  const nearest = Math.round(seconds * fps)
  const frames = nearest / fps < seconds ? nearest + 1 : nearest
  if (!Number.isSafeInteger(frames)) throw Error('영상이 너무 깁니다.')
  if (!Array.isArray(chapters)) throw Error('단원 목록을 확인하세요.')
  let last = 0
  const lines = [';FFMETADATA1']
  for (const { name, start, end } of chapters) {
    if (typeof name !== 'string' || !name.trim() || !Number.isFinite(start) || !Number.isFinite(end))
      throw Error('단원 이름과 시간을 확인하세요.')
    const a = Math.round(milliseconds(start))
    const b = Math.round(milliseconds(end))
    if (start < last || end > seconds || a >= b) throw Error('단원 시간 범위 오류 ' + name)
    const title = name.replace(/[\r\n]/g, ' ').replace(/[\\;#=]/g, '\\$&')
    lines.push('[CHAPTER]', 'TIMEBASE=1/1000', 'START=' + a, 'END=' + b, 'title=' + title)
    last = end
  }
  return { metadata: lines.join('\n') + '\n', frames, count: chapters.length }
}
