// Small helpers: repeatable random numbers, painted textures, tubes with a free shape, the red arrow.
import * as T from 'three'
export const rnd = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
export const mix = (a, b, k) => a + (b - a) * k
export const ease = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x) }
export const pop = x => x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.7 * Math.pow(x - 1, 3) + 1.7 * Math.pow(x - 1, 2)        // quick bounce

export function paint(w, h, draw, { srgb = true, repeat, mip = true } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace
  t.anisotropy = 8; if (repeat) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...repeat) } return t
}
export const speckle = (g, w, h, n, seed, lo, hi, r = 1.2, alpha = .5) => { const q = rnd(seed); for (let i = 0; i < n; i++) { const v = Math.round(mix(lo, hi, q())); g.fillStyle = `rgba(${v},${v},${v},${alpha * q()})`; const s = r * (.4 + q()); g.fillRect(q() * w, q() * h, s, s) } }

// tube along Y. path(t) -> [x, y, z], radius(t, angle) -> size, colour(t, angle) -> [r, g, b] (multiplied with the material)
export function tube(path, radius, colour, n = 60, m = 18) {
  const g = new T.BufferGeometry(), N = (n + 1) * (m + 1); g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(N * 2), 2)); g.setAttribute('color', new T.BufferAttribute(new Float32Array(N * 3).fill(1), 3))
  const id = []; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * (m + 1) + j, b = a + m + 1; id.push(a, b, a + 1, b, b + 1, a + 1) } g.setIndex(id)
  g.userData = { n, m }; shape(g, path, radius, colour); return g
}
export function shape(g, path, radius, colour) {
  const { n, m } = g.userData, P = g.attributes.position, U = g.attributes.uv, K = g.attributes.color
  for (let i = 0; i <= n; i++) { const t = i / n, c = path(t); for (let j = 0; j <= m; j++) { const a = j / m * Math.PI * 2, r = radius(t, j % m / m * Math.PI * 2), k = i * (m + 1) + j; P.setXYZ(k, c[0] + Math.cos(a) * r, c[1], c[2] - Math.sin(a) * r); U.setXY(k, j / m, c[1]); if (colour) K.setXYZ(k, ...colour(t, a)) } }
  g.computeVertexNormals(); const q = g.attributes.normal; for (let i = 0; i <= n; i++) { const a = i * (m + 1), b = a + m, x = q.getX(a) + q.getX(b), y = q.getY(a) + q.getY(b), z = q.getZ(a) + q.getZ(b), l = Math.hypot(x, y, z) || 1; q.setXYZ(a, x / l, y / l, z / l); q.setXYZ(b, x / l, y / l, z / l) }
  P.needsUpdate = K.needsUpdate = U.needsUpdate = q.needsUpdate = true; g.computeBoundingSphere(); return g
}

// solid red 3D arrow, tip at the origin, pointing along +X
export function arrow() {
  const s = new T.Shape(); [[0, 0], [-.62, .46], [-.62, .2], [-1.5, .2], [-1.5, -.2], [-.62, -.2], [-.62, -.46]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p)); s.closePath()
  const geo = new T.ExtrudeGeometry(s, { depth: .2, bevelEnabled: true, bevelSize: .05, bevelThickness: .06, bevelSegments: 5 }); geo.translate(-.06, 0, -.1)
  const m = new T.Mesh(geo, new T.MeshPhysicalMaterial({ color: 0xe0060c, roughness: .5, clearcoat: .25, clearcoatRoughness: .4, envMapIntensity: .45, emissive: 0x9a0004, emissiveIntensity: .5 })); m.castShadow = true
  const g = new T.Group(); g.add(m); g.visible = false
  // tip = point it touches, ang = direction in the picture (degrees, 0 = pointing right, -90 = down), size in scene units, k = seconds since it popped in
  g.aim = (camera, tip, ang, size, k) => {
    g.visible = k > 0; if (!g.visible) return; const a = ang * Math.PI / 180, s2 = Math.max(.001, size * pop(k / .32)), push = (.10 + .05 * Math.sin(k * 5)) * size
    g.quaternion.copy(camera.quaternion).multiply(new T.Quaternion().setFromEuler(new T.Euler(.5, .0, a, 'ZXY'))); const dir = new T.Vector3(Math.cos(a), Math.sin(a), 0).applyQuaternion(camera.quaternion); g.position.set(...tip).addScaledVector(dir, -push); g.scale.setScalar(s2)
  }
  return g
}
