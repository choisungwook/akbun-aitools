import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { TAU } from './math.js'

export const vec = (x, y, z) => new T.Vector3(x, y, z)
export function group(parent, x = 0, y = 0, z = 0) {
  const g = new T.Group()
  g.position.set(x, y, z)
  parent.add(g)
  return g
}

function grain() {
  const w = 256
  const bytes = new Uint8Array(w * w * 4)
  let seed = 1847
  for (let i = 0; i < bytes.length; i += 4) {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
    const value = seed >>> 24
    bytes.set([value, value, value, 255], i)
  }
  const texture = new T.DataTexture(bytes, w, w)
  texture.wrapS = texture.wrapT = T.RepeatWrapping
  texture.magFilter = T.LinearFilter
  texture.minFilter = T.LinearMipmapLinearFilter
  texture.generateMipmaps = true
  texture.needsUpdate = true
  return texture
}

export function alloys() {
  const bumpMap = grain()
  function finish(color, metalness, roughness, bumpScale = 0) {
    return new T.MeshStandardMaterial({
      color,
      metalness,
      roughness,
      bumpScale,
      bumpMap: bumpScale ? bumpMap : null,
    })
  }
  return {
    ceramic: finish(0xe4d6bf, 0.12, 0.48, 0.007),
    ivory: finish(0xf7ebd4, 0.2, 0.32, 0.002),
    inset: finish(0x998574, 0.42, 0.41, 0.004),
    silk: finish(0xd88782, 0.26, 0.39, 0.004),
    lacquer: finish(0xac424b, 0.32, 0.31, 0.005),
    claret: finish(0x7b2837, 0.32, 0.43, 0.004),
    oxblood: finish(0x521826, 0.42, 0.38),
    brass: finish(0xe9b773, 0.86, 0.26),
    copper: finish(0xc37c51, 0.8, 0.32),
    iron: finish(0x554e4e, 0.78, 0.31),
    graphite: finish(0x25242b, 0.56, 0.34),
    gap: finish(0x100f16, 0.25, 0.52),
    lamp: new T.MeshBasicMaterial({ color: 0xffdc99 }),
    green: new T.MeshBasicMaterial({ color: 0x8de7cc }),
  }
}

export function studio(scene, renderer) {
  const width = 256,
    height = 128
  const a = new Float32Array(width * height * 4)
  const lights = [
    [0.15, 0.36, 0.11, 0.19, 2.8, 1, 0.87, 0.7],
    [0.9, 0.4, 0.022, 0.25, 5, 1, 0.74, 0.58],
    [0.49, 0.32, 0.041, 0.2, 5.4, 0.85, 0.93, 1],
    [0.34, 0.6, 0.06, 0.22, 1.95, 1, 0.8, 0.6],
    [0.71, 0.12, 0.24, 0.05, 2.4, 1, 0.95, 0.88],
    [0.69, 0.64, 0.1, 0.12, 0.88, 0.64, 0.75, 1],
  ]
  for (let j = 0; j < height; j++) {
    for (let i = 0; i < width; i++) {
      const x = i / width,
        y = j / height,
        offset = 4 * (j * width + i)
      a[offset + 3] = 1
      for (const [u, v, rx, ry, p, r, g, b] of lights) {
        const value = p * Math.exp(-Math.pow((x - u) / rx, 4) - Math.pow((y - v) / ry, 4))
        a[offset] += value * r
        a[offset + 1] += value * g
        a[offset + 2] += value * b
      }
    }
  }
  const env = new T.DataTexture(a, width, height, T.RGBAFormat, T.FloatType)
  env.mapping = T.EquirectangularReflectionMapping
  env.needsUpdate = true
  const maker = new T.PMREMGenerator(renderer)
  scene.environment = maker.fromEquirectangular(env).texture
  scene.environmentIntensity = 0.49
  maker.dispose()
  env.dispose()
  scene.add(new T.HemisphereLight(0xfff7eb, 0xa7979b, 0.42))
  function light(color, strength, x, y, z) {
    const l = new T.DirectionalLight(color, strength)
    l.position.set(x, y, z)
    scene.add(l)
    return l
  }
  const key = light(0xffecd9, 2.35, -6, 10, 7)
  key.castShadow = true
  key.shadow.mapSize.set(2048, 2048)
  Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 0.2, far: 36 })
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.bias = -0.00024
  key.shadow.normalBias = 0.014
  key.shadow.radius = 2
  light(0xd6e9ff, 3.7, 6, 4, -5)
  light(0xffb48f, 0.68, -4, -4, -2)
  light(0xfff7ee, 0.32, 2, 1, 9)
}

export function mesh(parent, geometry, material, x = 0, y = 0, z = 0) {
  const o = new T.Mesh(geometry, material)
  o.position.set(x, y, z)
  parent.add(o)
  o.castShadow = o.receiveShadow = true
  return o
}
export function box(g, m, x, y, z, w, h, d, r = 0.03) {
  const shape = r ? new RoundedBoxGeometry(w, h, d, 2, Math.min(w / 2, h / 2, d / 2, r)) : new T.BoxGeometry(w, h, d)
  return mesh(g, shape, m, x, y, z)
}
export function disc(g, m, x, y, z, r, h) {
  return mesh(g, new T.CylinderGeometry(r, r, h, r < 0.06 ? 12 : 36).rotateX(Math.PI / 2), m, x, y, z)
}
export function ring(g, m, x, y, z, r, d) {
  return mesh(g, new T.TorusGeometry(r, d, 8, 48), m, x, y, z)
}
export function tube(g, m, points, r, segments = 24) {
  const curve = new T.CatmullRomCurve3(points.map((v) => vec(...v)))
  return mesh(g, new T.TubeGeometry(curve, segments, r, 7, false), m)
}
export function oval(g, m, x, y, z, w, h, d) {
  const shape = new T.SphereGeometry(1, 28, 18).scale(w, h, d)
  return mesh(g, shape, m, x, y, z)
}
export function pin(g, m, x, y, z, r = 0.049) {
  disc(g, m.gap, x, y, z, r * 1.17, 0.026)
  disc(g, m.brass, x, y, z + 0.02, r, 0.036)
  box(g, m.iron, x, y, z + 0.041, r * 1.58, r * 0.22, 0.008, 0).rotation.z = 0.6 + x * y
}
export function wheel(g, m, x, y, z, r, count) {
  const w = group(g, x, y, z)
  disc(w, m.iron, 0, 0, 0, r, 0.08)
  ring(w, m.brass, 0, 0, 0.043, r * 0.96, 0.014)
  disc(w, m.claret, 0, 0, 0.04, r * 0.78, 0.045)
  disc(w, m.brass, 0, 0, 0.077, r * 0.34, 0.032)
  for (let i = 0; i < count; i++) {
    const a = (TAU * i) / count
    box(w, m.brass, Math.cos(a) * r, Math.sin(a) * r, 0, r * 0.22, r * 0.16, 0.075, 0.006).rotation.z = a
    if (i % 2 === 0) disc(w, m.oxblood, Math.cos(a) * r * 0.57, Math.sin(a) * r * 0.57, 0.066, r * 0.1, 0.01)
  }
  pin(w, m, 0, 0, 0.102, r * 0.19)
  fold(w)
  return w
}

// Bake the rigid parts of each assembly, keeping hinges and sliding parts separate.
export function fold(parent) {
  const batches = new Map()
  for (const child of [...parent.children]) {
    if (!child.isMesh || Array.isArray(child.material)) continue
    child.updateMatrix()
    const geom = child.geometry.index ? child.geometry.toNonIndexed() : child.geometry.clone()
    geom.applyMatrix4(child.matrix)
    if (!batches.has(child.material)) batches.set(child.material, [])
    batches.get(child.material).push(geom)
    parent.remove(child)
    child.geometry.dispose()
  }
  for (const [material, geoms] of batches) {
    const merged = mergeGeometries(geoms)
    mesh(parent, merged, material)
    geoms.forEach((item) => item.dispose())
  }
  return parent
}
