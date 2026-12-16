import * as T from 'three'
import { group, mesh, vec } from './materials.js'
import { TAU, clamp, ease } from './math.js'

const steps = 38
const V = new T.Vector3()
function strand(parent, material, width, phase) {
  const data = new T.BufferGeometry()
  const sides = 6
  const position = new T.BufferAttribute(new Float32Array((steps + 1) * sides * 3), 3)
  const normal = new T.BufferAttribute(new Float32Array(position.array.length), 3)
  const index = []
  for (let i = 0; i < steps; i++)
    for (let j = 0; j < sides; j++) {
      const a = i * sides + j,
        b = i * sides + ((j + 1) % sides)
      index.push(a, b, a + sides, b, b + sides, a + sides)
    }
  data.setIndex(index)
  data.setAttribute('position', position)
  data.setAttribute('normal', normal)
  const line = mesh(parent, data, material)
  line.castShadow = false
  line.frustumCulled = false
  const radians = Array.from({ length: sides }, (_, j) => [Math.cos((TAU * j) / sides), Math.sin((TAU * j) / sides)])
  return (frames) => {
    for (let i = 0; i <= steps; i++) {
      const [p, n, b] = frames[i]
      const a = phase + i * 0.29
      const orbit = phase === 0 ? 0 : 0.057
      const ox = orbit * Math.sin(a),
        oy = orbit * Math.cos(a)
      const cx = p.x + n.x * ox + b.x * oy,
        cy = p.y + n.y * ox + b.y * oy,
        cz = p.z + n.z * ox + b.z * oy
      for (let j = 0; j < sides; j++) {
        const [u, v] = radians[j]
        const id = i * sides + j
        const x = u * n.x + v * b.x,
          y = u * n.y + v * b.y,
          z = u * n.z + v * b.z
        normal.setXYZ(id, x, y, z)
        position.setXYZ(id, cx + x * width, cy + y * width, cz + z * width)
      }
    }
    position.needsUpdate = normal.needsUpdate = true
  }
}

function cable(parent, m, a, b, bow) {
  const node = group(parent)
  const draw = [strand(node, m.copper, 0.029, 0), strand(node, m.brass, 0.014, 1), strand(node, m.brass, 0.012, 4)]
  const curve = new T.CubicBezierCurve3()
  const frames = Array.from({ length: steps + 1 }, () => [vec(), vec(), vec()])
  const lastA = vec(Infinity, 0, 0),
    lastB = vec(Infinity, 0, 0)
  function update(src, dst) {
    if (lastA.equals(src) && lastB.equals(dst)) return
    lastA.copy(src)
    lastB.copy(dst)
    const [x, y, z] = bow
    curve.v0.copy(src)
    curve.v3.copy(dst)
    curve.v1.lerpVectors(src, dst, 0.31).add(V.set(x, y, z))
    curve.v2.lerpVectors(src, dst, 0.69).add(V.set(x, y, z))
    for (let i = 0; i <= steps; i++) {
      const [p, n, b] = frames[i]
      curve.getPoint(i / steps, p)
      const tangent = curve.getTangent(i / steps, V)
      if (i) n.copy(frames[i - 1][1])
      else if (Math.abs(tangent.z) < 0.9) n.set(0, 0, 1)
      else n.set(1, 0, 0)
      b.crossVectors(tangent, n).normalize()
      n.crossVectors(b, tangent).normalize()
    }
    draw.forEach((fn) => fn(frames))
  }
  return { a, b, curve, update, node }
}

export function wiring(parent, material, links) {
  const metal = { copper: material.copper.clone(), brass: material.brass.clone() }
  for (const paint of Object.values(metal)) {
    paint.transparent = true
    paint.depthWrite = false
  }
  const cables = links.map(([a, b, bow]) => cable(parent, metal, a, b, bow))
  const shot = group(parent)
  const trace = []
  const light = new T.PointLight(0xffb25c, 3.8, 2.3, 1.4)
  shot.add(light)
  const bright = new T.MeshBasicMaterial({ color: 0xfff5c2 })
  const after = new T.MeshBasicMaterial({ color: 0xffb05c })
  const glow = new T.MeshBasicMaterial({
    color: 0xff8c41,
    transparent: true,
    opacity: 0.19,
    depthWrite: false,
    blending: T.AdditiveBlending,
  })
  const orb = new T.SphereGeometry(1, 14, 10)
  for (let i = 0; i < 24; i++) {
    const bead = mesh(shot, orb, i < 6 ? bright : after)
    bead.castShadow = false
    bead.scale.setScalar(0.149 * (1 - i / 24) ** 0.84)
    trace.push(bead)
  }
  const aura = mesh(shot, orb, glow)
  aura.castShadow = false
  aura.scale.setScalar(0.359)
  return (parts, pass, focus) => {
    metal.copper.opacity = metal.brass.opacity = 1 - ease(focus, 0.17, 0.85)
    let head = null
    shot.visible = !!pass
    for (const cable of cables) {
      const { a, b } = cable
      cable.node.visible = focus < 0.85
      if (!cable.node.visible) continue
      cable.update(parts[a].base.position, parts[b].base.position)
      if (!pass) continue
      if (!((pass.a === a && pass.b === b) || (pass.a === b && pass.b === a))) continue
      trace.forEach((v, i) => {
        const p = clamp(pass.u - 0.0092 * i)
        cable.curve.getPoint(pass.a === a ? p : 1 - p, v.position)
        v.position.z += 0.21 + 0.62 * Math.pow(Math.abs(2 * p - 1), 1.6)
      })
      head = trace[0].position
      light.position.copy(head)
      light.position.z += 0.67
      aura.position.copy(head)
    }
    return head
  }
}
