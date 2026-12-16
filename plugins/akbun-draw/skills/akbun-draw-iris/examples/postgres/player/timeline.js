import { clamp, ease, interval } from './math.js'

export function timeline(lesson) {
  if (!lesson.chapters.length || lesson.chapters.some((c) => !c.shots.length)) throw Error('각 단원에 장면을 넣으세요.')
  const shots = []
  const motion = new Map()
  let seconds = 0
  const chapters = lesson.chapters.map((chapter, c) => {
    const start = seconds
    chapter.shots.forEach((shot, i) => {
      if (!Number.isFinite(shot.seconds) || shot.seconds <= 0) throw Error('장면 시간을 초로 입력하세요.')
      if (shot.action && !shot.route.length) throw Error('동작을 수행할 부품이 없습니다.')
      if (shot.open && (shots.length || shot.route.length || shot.seconds < 7))
        throw Error('외장 도입은 첫 장면에 7초 이상 필요합니다.')
      if (shot.leg != null && (!Number.isFinite(shot.leg) || shot.leg <= 0)) throw Error('전달 시간을 확인하세요.')
      const n = shot.route.length - 1
      const flight = n > 0 ? n * (shot.leg || 0.89) : 0
      const enter = flight + (shot.action ? 1.13 : 0)
      const end = shot.seconds
      const required = flight + (shot.action ? 3.3 : 0.8)
      if (end + required * Number.EPSILON < required)
        throw Error(chapter.name + ' / ' + shot.title + ' 장면이 너무 짧습니다')
      const stop = seconds + end - (shot.action ? 1 : 0.21)
      shots.push({ ...shot, c, i, start: seconds, end: seconds + end, stop, flight, enter, number: shots.length })
      const part = shot.route.at(-1)
      if (part) {
        if (!motion.has(part)) motion.set(part, [])
        motion.get(part).push({ start: seconds + flight, span: end - flight })
      }
      seconds += end
    })
    return { ...chapter, start, end: seconds }
  })
  for (const shot of shots) {
    const next = shots[shot.number + 1]
    if (shot.action && next?.action && !next.flight && next.route.at(-1) === shot.route.at(-1)) {
      next.keepIn = true
      shot.keepOut = true
    }
    if (shot.action) {
      if (!next) shot.keepOut = true
      shot.actionStart = shot.start + (shot.keepIn ? 0.28 : shot.enter)
      shot.actionEnd = shot.end - (shot.keepOut ? 1.26 : 1.57)
    }
  }
  const ids = new Set(lesson.parts.map((p) => p.id))
  if (ids.size !== lesson.parts.length) throw Error('부품 id가 겹칩니다')
  for (const [from, to, bow] of lesson.links) {
    if (!ids.has(from) || !ids.has(to) || !Array.isArray(bow) || bow.length !== 3 || !bow.every(Number.isFinite))
      throw Error('연결 정보 오류 ' + from + ' → ' + to)
  }
  for (const c of chapters) {
    if (c.refs?.some((k) => !lesson.shelf?.[k])) throw Error('누락된 참고 자료 ' + c.name)
    if (c.plans?.some((k) => !lesson.plans?.[k])) throw Error('누락된 실행 계획 ' + c.name)
  }
  for (const shot of shots) {
    shot.route.forEach((id, i) => {
      if (!ids.has(id)) throw Error('없는 부품 ' + id)
      if (
        i > 0 &&
        !lesson.links.some(([a, b]) => (a === id && b === shot.route[i - 1]) || (a === shot.route[i - 1] && b === id))
      )
        throw Error('연결이 없습니다 ' + shot.route[i - 1] + ' → ' + id)
    })
    if (shot.flow.length !== Math.max(0, shot.route.length - 1)) throw Error('전달값 수를 확인하세요 ' + shot.title)
    if (shot.action && typeof lesson.actions[shot.action] !== 'function') throw Error('없는 동작 ' + shot.action)
  }
  function sample(time) {
    const at = clamp(time, 0, seconds)
    const shot = shots.find((s) => at < s.end) || shots.at(-1)
    const t = at - shot.start
    const chapter = chapters[shot.c]
    const { route, flight, seconds: len } = shot
    const leg = flight ? Math.min((t / flight) * (route.length - 1), route.length - 1) : 0
    const i = Math.floor(leg)
    const pass = t < flight ? { a: route[i], b: route[i + 1], u: leg - i, value: shot.flow[i] } : null
    const target = route.at(-1)
    const edge = Math.min(0.85, (len - flight) * 0.25)
    const focus = shot.action ? interval(t, shot.keepIn ? -edge : flight, shot.keepOut ? len + edge : len, edge) : 0
    const progress = shot.action
      ? clamp((at - shot.actionStart) / (shot.actionEnd - shot.actionStart))
      : ease(t, flight, len)
    const motor = (id) => (motion.get(id) || []).reduce((sum, e) => sum + clamp(at - e.start, 0, e.span), 0)
    return { at, shot, chapter, t, pass, target, focus, progress, motor }
  }
  const boundaries = shots.flatMap(({ start, stop, end }) => [start, stop, end])
  function seekTime(value, step) {
    const tick = Math.round(value / step)
    return boundaries.find((time) => Math.round(time / step) === tick) ?? value
  }
  return { shots, chapters, seconds, sample, seekTime }
}
