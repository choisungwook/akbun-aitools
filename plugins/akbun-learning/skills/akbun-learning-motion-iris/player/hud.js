import { ink } from './bench.js'
import { clamp, ease, TAU } from './math.js'

export const serif = 'IrisSerif,serif'
export const sans = 'IrisSans,sans-serif'
const mono = 'IrisMono,monospace'

export function layout(w, h) {
  const tall = w / h < 1.17
  if (tall) return { tall, cx: w * 0.5, cy: h * 0.34, w: w * 0.96, h: h * 0.65 }
  return { tall, cx: w * 0.663, cy: h * 0.497, w: w * 0.647, h: h * 0.92 }
}

export function backdrop(ctx, w, h, rect) {
  const { cx, cy } = rect
  const bg = ctx.createRadialGradient(cx, cy, 0, cx, cy, Math.max(w * 0.55, h * 0.68))
  bg.addColorStop(0, '#15191d')
  bg.addColorStop(0.53, '#080c10')
  bg.addColorStop(1, '#020407')
  ctx.fillStyle = bg
  ctx.fillRect(0, 0, w, h)
}
function lettering(g, s, x, y, font, color, align, width) {
  g.font = font
  g.fillStyle = color
  g.textAlign = align
  g.textBaseline = 'middle'
  g.fillText(s, x, y, width)
}
function code(g, sql, x, y, fs, w, center) {
  g.font = '500 ' + fs + 'px ' + mono
  const longest = Math.max(...sql.map((s) => g.measureText(s).width))
  const size = fs * Math.min(1, w / longest)
  const font = '500 ' + size + 'px ' + mono
  g.font = font
  for (const line of sql) {
    let start = x - (center ? g.measureText(line).width / 2 : 0)
    for (const token of line.split(/(\b[A-Z_]+\b|\b[0-9]+\b)/)) {
      const color = /^[A-Z]+$/.test(token) ? '#ffab9c' : /^\d+$/.test(token) ? '#ffd08e' : '#eee6db'
      lettering(g, token, start, y, font, color, 'left', w)
      start += g.measureText(token).width
    }
    y += size * 1.33
  }
}
function halo(g, x, y, r) {
  g.beginPath()
  g.arc(x, y, r, 0, TAU)
  g.stroke()
  g.beginPath()
  g.arc(x, y, r * 0.36, 0, TAU)
  g.fill()
}
function leader(g, dot, x, y, label, fs, active) {
  const col = active ? '#ffdc98' : '#d9c6b0'
  g.lineWidth = Math.max(1, fs * 0.052)
  g.fillStyle = g.strokeStyle = col
  const sign = x > dot.x ? 1 : -1
  g.beginPath()
  g.moveTo(dot.x, dot.y)
  g.lineTo(x - sign * fs * 0.62, y)
  g.lineTo(x, y)
  g.stroke()
  halo(g, dot.x, dot.y, fs * 0.26)
  lettering(g, label, x + sign * fs * 0.31, y, '500 ' + fs + 'px ' + sans, col, sign < 0 ? 'right' : 'left', fs * 7)
}
function tags(g, frame, info, r, W, H) {
  const { focus, pass, at } = frame
  const s = Math.min(r.w / 13.5, r.h / 11)
  const fs = Math.max(Math.min(W / 94, H / 50), Math.min(s * 0.404, W / 28))
  g.save()
  g.shadowColor = '#000'
  g.shadowBlur = fs * 0.36
  g.globalAlpha = ease(info.unfold, 0.78, 1) * (1 - ease(focus, 0, 0.23))
  const letters = info.labels
    .filter((l) => l.y > fs && l.y < H - fs && l.x > r.cx - r.w * 0.55 && l.x < r.cx + r.w * 0.6)
    .sort((a, b) => Number(b.active) - Number(a.active))
  const placed = []
  for (const p of letters) {
    const up = p.pos[1] > 1.3
    const lead = up ? -1 : 1
    const w = fs * (0.85 * p.name.length + 1.3)
    const x = clamp(p.x, Math.max(r.cx - r.w * 0.5, w * 0.5) + w * 0.5 * (r.tall ? 0 : 1), W - w * 0.5)
    let y = p.y + lead * s * 1.21
    y = clamp(y, fs * 1.1, r.cy + r.h * 0.52)
    if (!p.active && placed.some((box) => Math.abs(box.x - x) < (w + box.w) / 2 && Math.abs(box.y - y) < fs * 1.32))
      continue
    placed.push({ x, y, w })
    g.font = '500 ' + fs + 'px ' + sans
    const color = p.active ? '#ffda8f' : '#e1d8ce'
    const wid = g.measureText(p.name).width
    g.fillStyle = p.active ? '#371f19ed' : '#06090dbd'
    g.beginPath()
    g.roundRect(x - wid / 2 - fs * 0.36, y - fs * 0.65, wid + fs * 0.72, fs * 1.3, fs * 0.28)
    g.fill()
    lettering(g, p.name, x, y, '500 ' + fs + 'px ' + sans, color, 'center', w)
  }
  if (pass && info.head) {
    const h = info.head
    const font = '600 ' + fs * 1.02 + 'px ' + sans
    g.font = font
    const width = g.measureText(pass.value).width + fs * 1.2
    const x = clamp(h.x, r.cx - r.w * 0.49 + width / 2, W - width / 2 - fs * 0.57)
    const clean = (y) =>
      y >= fs * 1.1 &&
      y < r.cy + r.h * 0.48 &&
      placed.every((box) => Math.abs(box.x - x) > (box.w + width) / 2 || Math.abs(y - box.y) > fs * 1.5)
    const candidates = [-1.55, 1.55, -2.42, 2.42].map((d) => h.y + d * fs)
    const y = candidates.find(clean) ?? clamp(h.y - 1.55 * fs, fs * 1.1, r.cy + r.h * 0.46)
    g.fillStyle = '#ffdfaa'
    g.beginPath()
    g.roundRect(x - width / 2, y - fs * 0.78, width, fs * 1.56, fs * 0.76)
    g.fill()
    g.shadowBlur = 0
    lettering(g, pass.value, x, y, font, '#291511', 'center', width)
  }
  g.restore()
}
export function caption(g, W, H, rect, frame, info) {
  const { shot, chapter, focus, t, pass } = frame
  const tall = rect.tall
  const s = tall ? Math.min(W / 856, H / 1320) : Math.min(W / 1488, H / 785)
  const center = tall ? 'center' : 'left'
  const x = tall ? W / 2 : Math.max(W * 0.049, Math.min(W * 0.1, (W - 1960 * s) / 2))
  const max = tall ? W * 0.92 : Math.min(W * 0.302, W * 0.367 - x)
  const y = tall ? H * 0.718 : H * 0.446
  const body = tall ? 36 * s : 27 * s
  const title = tall ? 65 * s : 54 * s
  const shade = tall
    ? g.createLinearGradient(0, H * 0.606, 0, H * 0.699)
    : g.createLinearGradient(W * 0.207, 0, W * 0.393, 0)
  shade.addColorStop(0, tall ? '#02040700' : '#020407f0')
  shade.addColorStop(1, tall ? '#020407ed' : '#02040700')
  g.fillStyle = shade
  g.fillRect(0, 0, W, H)
  if (info) tags(g, frame, info, rect, W, H)
  if (info && !info.flat && focus > 0.85) {
    const label = info.labels.find((l) => l.id === frame.target)
    const fs = tall ? Math.min(W * 0.035, H * 0.026) : Math.min(22 * s, W * 0.0145)
    g.save()
    g.globalAlpha = ease(focus, 0.85, 1)
    const sign = 1
    const end = label.x + sign * fs * (tall ? 4.43 : 5.18)
    leader(g, { x: label.x + sign * fs * 1.96, y: label.y }, end, label.y - fs * 1.56, label.name, fs, true)
    g.restore()
  }
  if (info && pass) {
    const from = info.labels.find((l) => l.id === pass.a)
    const to = info.labels.find((l) => l.id === pass.b)
    const label = from.name + '   →   ' + to.name
    const fs = (tall ? 31 : 23) * s
    lettering(g, label, x, H * (tall ? 0.617 : 0.264), '500 ' + fs + 'px ' + sans, ink.teal, center, max)
  }
  g.save()
  const a = shot.open ? 1 : ease(t, 0, 0.265)
  g.globalAlpha = 0.37 + 0.63 * a
  const kick = tall ? 28 * s : 20 * s
  const kicker = chapter.tag + (shot.open ? '' : '    ·    ' + (shot.i + 1) + ' / ' + chapter.shots.length)
  lettering(g, kicker, x, y - title * 0.98, '500 ' + kick + 'px ' + sans, ink.gold, center, max)
  lettering(g, shot.title, x, y + (1 - a) * 10 * s, '400 ' + title + 'px ' + serif, '#fff9ef', center, max)
  const lines = shot.caption.split('\n')
  lines.forEach((l, i) =>
    lettering(
      g,
      l,
      x,
      y + title * 0.68 + body * (i * 1.42 + 0.67),
      '400 ' + body + 'px ' + sans,
      '#e4e1de',
      center,
      max
    )
  )
  g.restore()
  const sql = shot.sql || chapter.sql
  if (sql?.length) {
    const sy = tall ? H * 0.866 : H * 0.68
    code(g, sql, x, sy, (tall ? 30 : 23) * s, max, tall)
  }
  if (!tall && shot.open && chapter.byline) {
    lettering(g, chapter.byline, x, H * 0.726, '400 ' + 21 * s + 'px ' + sans, '#bdb5ab', 'left', max)
  }
}
