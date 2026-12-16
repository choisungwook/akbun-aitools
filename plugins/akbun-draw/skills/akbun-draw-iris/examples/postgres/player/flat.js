import { ink, colors, makePath } from './bench.js'
import { ease, mix, TAU } from './math.js'
import { sans } from './hud.js'

function tools(ctx) {
  const queue = []
  const paint = (key) => '#' + colors[key][0].toString(16).padStart(6, '0')
  function text(value, x, y, size = 0.32, color = 'ivory', z = 0.23, max = 8.3) {
    queue.push([
      z,
      () => {
        ctx.textAlign = 'center'
        ctx.textBaseline = 'middle'
        ctx.font = '600 ' + size * 100 + 'px ' + sans
        ctx.fillStyle = ink[color] || color
        ctx.fillText(value, x * 100, -y * 100, max * 100)
      },
    ])
  }
  function tile(value, x, y, w, h = 0.62, key = 'cream', z = 0.13, size = 0.3) {
    queue.push([
      z,
      () => {
        ctx.fillStyle = paint(key)
        ctx.beginPath()
        ctx.roundRect((x - w / 2) * 100, (-y - h / 2) * 100, w * 100, h * 100, 8)
        ctx.fill()
      },
    ])
    if (value !== '') text(value, x, y, size, colors[key][1], z + 0.12, w - 0.095)
  }
  function wire(x, y, u, v, key = 'muted', width = 0.041, z = 0.055) {
    queue.push([
      z,
      () => {
        ctx.strokeStyle = paint(key)
        ctx.lineWidth = width * 100
        ctx.beginPath()
        ctx.moveTo(x * 100, -y * 100)
        ctx.lineTo(u * 100, -v * 100)
        ctx.stroke()
      },
    ])
  }
  function bearing(x, y, r, a) {
    for (let i = 0; i < 6; i++) {
      wire(x, y, x + r * Math.cos(a + (i * TAU) / 6), y + r * Math.sin(a + (i * TAU) / 6), 'gold', 0.05, 0.14)
    }
  }
  const draw = () => queue.sort(([a], [b]) => a - b).forEach(([, fn]) => fn())
  return { text, tile, wire, path: makePath(wire), bearing, draw }
}

export function overview(lesson, ctx, frame, r) {
  const { shot, t, pass, focus, target, progress } = frame
  const s = Math.min(r.w / 13.27, r.h / 10.89)
  const unfold = shot.open ? ease(t, 0.45, 5) : 1
  const labels = lesson.parts.map((o) => ({
    ...o,
    x: r.cx + mix(o.seat[0], o.pos[0], unfold) * s,
    y: r.cy - mix(o.seat[1], o.pos[1], unfold) * s,
    active: o.id === (pass?.b || target),
  }))
  const find = (id) => labels.find((l) => l.id === id)
  let head = null
  if (focus < 0.7) {
    ctx.lineWidth = 0.046 * s
    for (const [a, b] of lesson.links) {
      const start = find(a),
        end = find(b)
      ctx.strokeStyle = '#ad7547'
      ctx.beginPath()
      ctx.moveTo(start.x, start.y)
      ctx.lineTo(end.x, end.y)
      ctx.stroke()
    }
    for (const { x, y, active, id } of labels) {
      ctx.lineWidth = 0.045 * s
      ctx.fillStyle = active ? '#b04749' : '#611e2d'
      ctx.strokeStyle = active ? ink.gold : '#af7d54'
      ctx.beginPath()
      ctx.roundRect(x - 0.91 * s, y - 0.63 * s, 1.82 * s, 1.26 * s, s * 0.25)
      ctx.fill()
      ctx.stroke()
      for (let i = 0; i < 7; i++) {
        const a = frame.motor(id) + (i * TAU) / 7
        ctx.beginPath()
        ctx.moveTo(x, y)
        ctx.lineTo(x + s * 0.44 * Math.cos(a), y + s * 0.44 * Math.sin(a))
        ctx.stroke()
      }
    }
    if (pass) {
      const a = find(pass.a),
        b = find(pass.b)
      head = { x: mix(a.x, b.x, pass.u), y: mix(a.y, b.y, pass.u) }
      ctx.fillStyle = ink.gold
      ctx.beginPath()
      ctx.arc(head.x, head.y, s * 0.182, 0, TAU)
      ctx.fill()
    }
  } else {
    const d = Math.min(r.w / 10.1, r.h / 7.7)
    const label = find(target)
    label.x = r.cx
    label.y = r.cy - d * 3.12
    ctx.save()
    ctx.translate(r.cx, r.cy + d * 0.35)
    ctx.scale(d / 100, d / 100)
    const view = tools(ctx)
    view.tile('', 0, 0, 9.18, 5.6, 'dark', -0.55)
    view.text(label.name, 0, 3.32, 0.47, 'gold')
    frame.operation(view, progress)
    view.draw()
    ctx.restore()
  }
  return { labels, head, unfold, flat: true }
}
