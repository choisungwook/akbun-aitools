import lesson from '../references/postgres/lesson.js'
import { stage } from './stage.js'
import { clamp, stamp } from './math.js'
import { get, notebook } from './notebook.js'

const canvas = document.querySelector('canvas')
const player = stage(lesson, canvas)
const { seconds, shots, chapters } = player.graph
const orbit = player.orbit
const seek = get('seek')
const detail = get('detail')
const mobile = 'ontouchstart' in window
const intro = chapters[0].shots[0].open ? chapters[0].shots[0].seconds - 0.52 : 0

function fit() {
  const { clientWidth: w, clientHeight: h } = canvas
  const scale = Math.min(devicePixelRatio, Math.sqrt(2640000 / Math.max(w * h, 1)))
  player.resize(Math.max(1, Math.round(w * scale)), Math.max(1, Math.round(h * scale)))
}

function nav(id, index) {
  const el = get(id)
  const current = el.children[index]
  for (const b of el.children) b.toggleAttribute('aria-current', b === current)
  if (current) el.scrollLeft = current.offsetLeft - el.offsetLeft - (el.clientWidth - current.clientWidth) / 2
}
function button(bar, label, click) {
  const node = document.createElement('button')
  node.textContent = label
  node.onclick = click
  bar.append(node)
  return node
}

function run() {
  let variant
  let time = 0,
    frame,
    speed = 1,
    one = false,
    running = false,
    last = 0,
    loop = 0,
    rest = false
  const book = notebook(lesson, pause)
  const hideHint = () => !detail.hidden || frame?.focus > 0.02 || (running && time > intro + 1)
  const hint = player.machine
    ? mobile
      ? '드래그로 회전 · 두 손가락으로 확대'
      : '드래그로 회전   ·   휠로 확대   ·   부품을 눌러 설명 보기'
    : '평면 보기 · WebGL 2를 지원하면 회전할 수 있습니다'
  document.querySelector('h1').textContent = lesson.title
  get('subtitle').textContent = lesson.subtitle
  get('hint').textContent = hint
  get('sources').hidden = !lesson.shelf || !Object.keys(lesson.shelf).length
  get('full').hidden = !document.fullscreenEnabled
  get('home').hidden = !player.machine
  seek.max = seconds
  const bar = get('chapters')
  chapters.forEach((chapter, i) => {
    const btn = button(bar, chapter.name, () => go(chapter.start))
    const index = document.createElement('span')
    index.textContent = String(i).padStart(2, '0')
    btn.prepend(index)
    if (i) {
      const mark = document.createElement('i')
      mark.style.left = (chapter.start / seconds) * 100 + '%'
      get('ticks').append(mark)
    }
  })

  function draw() {
    const old = frame
    frame = player.show(time, variant)
    const { shot, chapter } = frame
    if (old?.shot.c !== shot.c) {
      const practice = chapter.shots.find((s) => s.exercise)
      get('practice').hidden = !practice
      get('practice').textContent = practice?.exercise.label || ''
      nav('chapters', shot.c)
      const strip = get('steps')
      strip.replaceChildren()
      for (const step of shots.filter((s) => s.c === shot.c)) button(strip, step.title, () => go(step.start))
    }
    if (old?.shot.number !== shot.number || old?.shot.caption !== shot.caption) {
      nav('steps', shot.i)
      get('summary').textContent =
        chapter.name + '. ' + shot.title + '. ' + shot.caption + ' ' + (shot.sql || chapter.sql || []).join(' ')
    }
    seek.value = time
    seek.style.setProperty('--p', (time / seconds) * 100 + '%')
    get('time').textContent = stamp(time) + ' / ' + stamp(seconds)
    get('hint').hidden = hideHint()
  }
  function state() {
    get('pauseGlyph').style.display = running ? '' : 'none'
    get('playGlyph').style.display = running ? 'none' : ''
    get('play').setAttribute('aria-label', running ? '일시 정지' : time >= seconds ? '처음부터 재생' : '재생')
    get('hint').hidden = hideHint()
  }
  function pause() {
    cancelAnimationFrame(loop)
    running = false
    state()
  }
  function tick(now) {
    if (!running) return
    const dt = clamp((now - last) / 1000, 0, 0.145)
    last = now
    const stop = frame.shot.stop
    const next = Math.min(seconds, time + dt * speed)
    if ((variant || one) && time < stop && next >= stop) {
      time = stop
      rest = true
      pause()
    } else time = next
    draw()
    if (time >= seconds) pause()
    if (running) loop = requestAnimationFrame(tick)
  }
  function play() {
    if (running) return
    detail.hidden = true
    if (rest && variant) time = frame.shot.start
    else if (rest && one) time = shots[frame.shot.number + 1]?.start ?? 0
    if (time >= seconds) time = 0
    rest = false
    running = true
    state()
    draw()
    last = performance.now()
    loop = requestAnimationFrame(tick)
  }
  function toggle() {
    if (running) pause()
    else play()
  }
  function jump(at) {
    variant = undefined
    time = clamp(at, 0, seconds)
    rest = false
    detail.hidden = true
    player.home()
    draw()
  }
  function go(at) {
    jump(at)
    play()
  }
  function step(delta) {
    const i = clamp(frame.shot.number + delta, 0, shots.length - 1)
    go(shots[i].start)
  }
  function reset() {
    player.home()
    detail.hidden = true
    draw()
  }
  function full() {
    if (document.fullscreenElement) document.exitFullscreen()
    else document.documentElement.requestFullscreen?.()
  }
  function inspect(part) {
    pause()
    detail.querySelector('h2').textContent = part.name
    detail.querySelector('p').textContent = part.role
    const moment =
      shots.find((s) => s.action && s.route.at(-1) === part.id) || shots.find((s) => s.route.includes(part.id))
    get('locate').hidden = !moment
    get('locate').onclick = () => go(moment.start)
    detail.hidden = false
    state()
  }

  get('play').onclick = toggle
  get('previous').onclick = () => step(-1)
  get('next').onclick = () => step(1)
  get('parts').onclick = () => {
    pause()
    jump(intro)
  }
  detail.querySelector('.close').onclick = () => {
    detail.hidden = true
    state()
  }
  get('home').onclick = reset
  get('full').onclick = full
  get('sources').onclick = book.sources
  get('notes').onclick = () => book.notes(chapters[frame.shot.c], frame.shot.c, variant)
  get('practice').onclick = () => {
    const s = shots.find((s) => s.c === frame.shot.c && s.exercise)
    book.practice(s.exercise, (change) => {
      jump(s.start)
      variant = change
      play()
    })
  }
  get('mode').onclick = () => {
    one = !one
    get('mode').setAttribute('aria-pressed', String(one))
    if (!one && !variant) rest = false
  }
  get('rate').onclick = () => {
    const rates = [0.5, 0.75, 1, 1.25, 1.5, 2]
    speed = rates[(rates.indexOf(speed) + 1) % rates.length]
    get('rate').textContent = speed + '×'
  }
  seek.oninput = () => {
    pause()
    time = player.graph.seekTime(seek.valueAsNumber, Number(seek.step))
    const { start, stop, end } = frame.shot
    if (time < start || time >= end) variant = undefined
    rest = !!variant && time >= stop
    detail.hidden = true
    draw()
  }
  document.onkeydown = (e) => {
    if (book.panel.open || e.metaKey || e.altKey || e.ctrlKey) return
    if (e.key === ' ' && e.target instanceof HTMLButtonElement) return
    if (e.target === seek && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) return
    const key = e.key.toLowerCase()
    const shortcuts = {
      ' ': toggle,
      arrowleft: () => step(-1),
      arrowright: () => step(1),
      r: reset,
      f: full,
      home: () => go(0),
      escape: reset,
    }
    if (!Object.hasOwn(shortcuts, key)) return
    e.preventDefault()
    shortcuts[key]()
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause()
  })
  const points = new Map()
  let moved = false
  const distance = () => {
    const [a, b] = points.values()
    return Math.max(1, Math.hypot(b.x - a.x, b.y - a.y))
  }
  canvas.onpointerdown = (e) => {
    if (e.button !== 0) return
    canvas.setPointerCapture(e.pointerId)
    moved = points.size > 0
    points.set(e.pointerId, { x: e.clientX, y: e.clientY })
  }
  canvas.onpointermove = (e) => {
    const p = points.get(e.pointerId)
    if (!p || !player.machine) return
    const dx = e.clientX - p.x,
      dy = e.clientY - p.y
    if (!moved && Math.hypot(dx, dy) < 4) return
    const before = points.size === 2 ? distance() : 0
    p.x = e.clientX
    p.y = e.clientY
    moved = true
    pause()
    if (before) orbit.zoom = clamp((orbit.zoom * distance()) / before, 0.72, 2.1)
    else {
      orbit.yaw += dx * 0.009
      orbit.pitch = clamp(orbit.pitch + dy * 0.008, -1.09, 1.09)
    }
    draw()
  }
  canvas.onpointercancel = (e) => points.delete(e.pointerId)
  canvas.onpointerup = (e) => {
    if (!points.delete(e.pointerId) || moved) return
    const box = canvas.getBoundingClientRect()
    const x = ((e.clientX - box.left) * canvas.width) / box.width
    const y = ((e.clientY - box.top) * canvas.height) / box.height
    const hit = player.pick(x, y)
    if (hit) inspect(hit)
    else toggle()
  }
  canvas.onwheel = (e) => {
    if (!player.machine) return
    e.preventDefault()
    pause()
    orbit.zoom = clamp(orbit.zoom * Math.exp(-e.deltaY * 0.00128), 0.72, 2.1)
    draw()
  }
  canvas.ondblclick = reset
  new ResizeObserver(() => {
    fit()
    draw()
  }).observe(canvas)
  fit()
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    jump(intro)
    state()
  } else play()
}

document.title = lesson.title + ' · ' + lesson.subtitle
Promise.allSettled([...document.fonts].map((face) => face.load())).then(() => {
  if (location.hash === '#capture') {
    document.body.classList.add('capture')
    player.resize(innerWidth, innerHeight)
    player.show(0)
    const { seconds, chapters } = player.graph
    window.iris = { ...player, canvas, seconds, chapters }
  } else run()
})
