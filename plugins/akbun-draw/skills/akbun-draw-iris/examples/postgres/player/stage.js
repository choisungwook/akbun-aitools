import { scene } from './scene.js'
import { backdrop, caption, layout } from './hud.js'
import { timeline } from './timeline.js'
import { overview } from './flat.js'

export function stage(lesson, canvas) {
  const graph = timeline(lesson)
  const ctx = canvas.getContext('2d', { alpha: false })
  const surface = document.createElement('canvas')
  const orbit = { yaw: 0, pitch: 0, zoom: 1 }
  let machine, info, last
  if (surface.getContext('webgl2', { alpha: true, antialias: true, preserveDrawingBuffer: true }))
    machine = scene(lesson, surface)
  function resize(w, h) {
    canvas.width = w
    canvas.height = h
    machine?.size(w, h)
  }
  function show(time, variant) {
    const { width, height } = canvas
    const r = layout(width, height)
    const frame = graph.sample(time)
    frame.operation = lesson.actions[frame.shot.action]
    if (variant) {
      const { title, caption, result, sql, operation } = variant
      frame.chapter = { ...frame.chapter, tag: '가정 실험' }
      frame.shot = { ...frame.shot, title, caption: frame.progress === 1 ? result : caption, sql }
      frame.operation = operation
    }
    backdrop(ctx, width, height, r)
    last = frame
    info = machine ? machine.draw(frame, r, orbit) : overview(lesson, ctx, frame, r)
    if (machine) ctx.drawImage(surface, 0, 0)
    caption(ctx, width, height, r, frame, info)
    return frame
  }
  function home() {
    Object.assign(orbit, { yaw: 0, pitch: 0, zoom: 1 })
  }
  function pick(x, y) {
    if (info.unfold < 0.79 || last.focus > 0.02) return
    if (machine) return machine.pick(x, y)
    const r = layout(canvas.width, canvas.height)
    const s = Math.min(r.w / 13.27, r.h / 10.89)
    return info.labels.find((o) => Math.abs(x - o.x) < s && Math.abs(y - o.y) < s * 0.7)
  }
  return { graph, show, home, resize, orbit, machine, pick, lesson }
}
