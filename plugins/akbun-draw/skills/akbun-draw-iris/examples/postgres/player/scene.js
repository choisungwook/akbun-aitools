import * as T from 'three'
import { group, vec, alloys, studio } from './materials.js'
import { enclosure } from './shell.js'
import { component } from './parts.js'
import { wiring } from './links.js'
import { bench } from './bench.js'
import { ease, mix } from './math.js'

export function scene(lesson, canvas) {
  const renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true })
  renderer.toneMapping = T.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.05
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const view = new T.PerspectiveCamera(32, 1, 0.1, 110)
  const space = new T.Scene()
  studio(space, renderer)
  const m = alloys()
  const world = group(space)
  const split = enclosure(world, m, lesson.emblem)
  const internals = group(world)
  const parts = Object.fromEntries(lesson.parts.map((p) => [p.id, component(internals, m, p.form)]))
  const connect = wiring(internals, m, lesson.links)
  const platform = bench(space, m)
  const spot = new T.PointLight(0xffb16e, 0, 5)
  space.add(spot)
  const ray = new T.Raycaster()
  let W = 1,
    H = 1
  function size(w, h) {
    W = w
    H = h
    renderer.setSize(w, h, false)
  }
  function project(v) {
    v.project(view)
    return { x: ((v.x + 1) * W) / 2, y: ((1 - v.y) * H) / 2 }
  }
  function draw(frame, rect, orbit) {
    const { shot, at, t, focus, progress, pass, target } = frame
    const age = shot.open ? t : 10
    const unfold = ease(age, 3.85, 6.93)
    const slide = ease(age, 0.75, 3.89)
    const advance = ease(age, 4.4, 7.7)
    const planet = 0.56 - 0.91 * slide + 0.39 * advance
    const yaw = mix(planet + 0.107 * Math.sin(at * 0.41), -0.035, focus) + orbit.yaw
    const pitch = mix(0.239 - 0.175 * advance + 0.033 * Math.cos(at * 0.43), 0.034, focus) + orbit.pitch
    world.rotation.set(pitch, yaw, 0, 'XYZ')
    const fit = (w, h) => Math.max((h * H) / rect.h, (w * H) / rect.w)
    const near = fit(7, 8.35),
      far = fit(13.28, 10.89)
    const field = mix(
      mix(near, far, ease(age, 0.53, 4.14)) + 0.98 * Math.sin(advance * Math.PI),
      fit(10.61, 9.71),
      focus
    )
    view.position.set(0, 0, field / (2 * Math.tan((view.fov * Math.PI) / 360)) / orbit.zoom)
    view.setViewOffset(W, H, W / 2 - rect.cx, H / 2 - rect.cy, W, H)
    view.updateProjectionMatrix()
    view.updateMatrixWorld()
    split(age)
    internals.position.z = -focus * 4.75
    const highlight = pass ? pass.b : target
    for (const spec of lesson.parts) {
      const p = parts[spec.id]
      const active = target === spec.id
      const o = p.base
      const fraction = ease(unfold, spec.lag || 0, 1)
      o.position.lerpVectors(vec(...spec.seat), vec(...spec.pos), fraction)
      o.position.z += 0.077 * Math.sin(at * 0.93 + spec.pos[0]) * unfold
      o.position.x += 0.075 * Math.cos(at * 0.67 + spec.pos[1]) * unfold
      o.rotation.y = spec.pos[0] * -0.049 * fraction + 0.093 * Math.sin(at * 0.58 + spec.pos[1])
      o.rotation.x = spec.pos[1] * 0.026 * fraction
      const s = mix(0.59, 1, fraction)
      o.scale.setScalar(s)
      if (active && focus > 0) {
        const pole = vec(0, 2.52, 2.17)
        pole.applyQuaternion(world.quaternion.clone().invert()).sub(internals.position)
        o.position.lerp(pole, focus)
        o.rotation.y *= 1 - focus
        o.scale.setScalar(mix(s, 0.94, focus))
      } else if (focus > 0) {
        o.position.multiplyScalar(1 + focus * 1.45)
        o.scale.multiplyScalar(1 - focus * 0.94)
      }
      o.visible = active || focus < 0.996
      p.drive(at * 0.16 + 0.84 * frame.motor(spec.id))
    }
    const head = connect(parts, pass, focus)
    spot.intensity = highlight ? 3.8 : 0
    if (highlight)
      spot.position
        .copy(parts[highlight].base.position)
        .add(internals.position)
        .applyQuaternion(world.quaternion)
        .add(vec(-0.57, 0.85, 1.64))
    const bench = platform.root
    bench.visible = focus > 0.025
    if (bench.visible) {
      bench.position.set(0, mix(1.24, -1.08, focus), mix(-3, 2.17, focus))
      bench.rotation.set(
        0.083 + 0.107 * Math.sin(progress * Math.PI) + Math.sin(orbit.pitch) * 0.36,
        -0.129 + 0.222 * progress + Math.sin(orbit.yaw) * 0.46,
        0
      )
      bench.scale.setScalar(0.15 + 0.85 * focus)
      platform.render(frame.operation, progress, focus)
    }
    renderer.render(space, view)
    const labels = lesson.parts.map((p) => {
      const worldPos = parts[p.id].base.getWorldPosition(vec())
      return { ...p, ...project(worldPos), active: p.id === highlight }
    })
    return { labels, head: head ? project(internals.localToWorld(head.clone())) : null, unfold }
  }
  function pick(x, y) {
    ray.setFromCamera({ x: (2 * x) / W - 1, y: 1 - (2 * y) / H }, view)
    const targets = Object.values(parts)
      .map((p) => p.base)
      .filter((g) => g.visible)
    const hit = ray.intersectObjects(targets, true)[0]
    if (!hit) return
    let chosen = hit.object
    while (chosen.parent !== internals) chosen = chosen.parent
    return lesson.parts.find((p) => parts[p.id].base === chosen)
  }
  return { size, draw, pick }
}
