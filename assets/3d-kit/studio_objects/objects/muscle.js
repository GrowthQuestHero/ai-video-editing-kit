// Thigh muscle: the whole muscle cut open, and a close bundle of fibers that can stretch, tear, swell, heal and grow. Everything runs along Y.
import * as T from 'three'
import { paint, rnd, clamp, mix, ease, tube, shape } from '../studio/tools.js'

const streaks = (base, seed, bands, soft = 1) => paint(256, 1024, (g, w, h) => {
  g.fillStyle = base; g.fillRect(0, 0, w, h); const q = rnd(seed)
  for (let i = 0; i < 260; i++) { const x = q() * w, d = q() < .5; g.fillStyle = d ? `rgba(70,0,6,${(.05 + q() * .16) * soft})` : `rgba(255,165,150,${(.03 + q() * .10) * soft})`; for (const o of [0, -w, w]) g.fillRect(x + o, 0, 1 + q() * 5, h) }
  if (bands) for (let y = 0; y < h; y += 32) { const d = g.createLinearGradient(0, y, 0, y + 32); d.addColorStop(0, 'rgba(60,0,5,.42)'); d.addColorStop(.28, 'rgba(60,0,5,.10)'); d.addColorStop(.6, 'rgba(255,170,150,.16)'); d.addColorStop(1, 'rgba(60,0,5,.36)'); g.fillStyle = d; g.fillRect(0, y, w, 32) }
}, { repeat: [1, .5] })
export const flesh = (o = {}) => new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: .42, clearcoat: .55, clearcoatRoughness: .28, sheen: .5, sheenColor: new T.Color(0xff6a55), sheenRoughness: .5, vertexColors: true, ...o })

// cut end of a bundle: many small fiber ends in a pale net
function endPicture(seed, base = '#b3202a', net = 'rgba(242,190,176,.95)', count = 60) {
  return paint(512, 512, (g, w) => { const q = rnd(seed), p = []; g.fillStyle = '#c47a70'; g.fillRect(0, 0, w, w); const n = Math.round(Math.sqrt(count * 1.27)); const s = w / n
    for (let i = -1; i <= n; i++) for (let j = -1; j <= n; j++) { const x = (i + (j % 2 ? .5 : 0) + .5 + (q() - .5) * .3) * s, y = (j + .5 + (q() - .5) * .3) * s; const k = 7; g.beginPath(); for (let a = 0; a <= k; a++) { const r = s * (.585 + (q() - .5) * .07), t = a / k * 6.283 + i; a ? g.lineTo(x + Math.cos(t) * r, y + Math.sin(t) * r) : g.moveTo(x + Math.cos(t) * r, y + Math.sin(t) * r) } g.closePath(); const l = q(); g.fillStyle = `rgb(${128 + l * 46 | 0},${12 + l * 18 | 0},${20 + l * 16 | 0})`; g.fill(); const d = g.createRadialGradient(x, y, 0, x, y, s * .5); d.addColorStop(0, 'rgba(255,110,95,.22)'); d.addColorStop(1, 'rgba(80,0,8,.25)'); g.fillStyle = d; g.fill() } })
}

// whole muscle, belly at the cut (y = 0, facing up), tendon at the bottom
export function thigh() {
  const G = new T.Group(), q = rnd(8), map = streaks('#a81c26', 4, false, .8), mat = flesh({ map, bumpMap: map, bumpScale: 3, roughness: .56, clearcoat: .22, clearcoatRoughness: .42, envMapIntensity: .7 }), cap = [1, 2, 3].map(i => flesh({ map: endPicture(i), roughness: .34, vertexColors: false }))
  const L = 5.4, R = y => { const k = clamp(-y / L); return mix(1, .13, ease(.18, .92, k)) }                                 // narrows into the tendon
  const N = 34, gold = Math.PI * (3 - Math.sqrt(5)), put = (m) => { m.castShadow = m.receiveShadow = true; G.add(m); return m }
  const free = new Set([0, 1, 2, 3, 4, 6, 7])
  for (let i = 0; i < N; i++) {
    const rr = Math.sqrt((i + .5) / N) * 1.06, a = i * gold, x = Math.cos(a) * rr, z = Math.sin(a) * rr, outer = rr > .85, top = free.has(i) ? .34 - i * .03 + q() * .06 : outer ? -.10 - q() * .04 : q() * .06, r0 = .262 * (.95 + q() * .10), tw = (q() - .5) * .25
    const col = t => { const y = -L + t * (L + top), k = 1 - ease(-L * .93, -L * .60, y); return [mix(1, 2.0, k), mix(1, 6.6, k), mix(1, 4.9, k)] }                                                                          // red belly, pale tendon
    const path = t => { const y = -L + t * (L + top), s = R(y), b = a + tw * y * .3; return [Math.cos(b) * rr * s, y, Math.sin(b) * rr * s] }, rad = (t, an) => { const y = -L + t * (L + top); return r0 * Math.max(.45, R(y)) * (1 + .05 * Math.sin(an * 3 + i) + .02 * Math.sin(an * 7 + y * 2)) * (t > .985 ? .93 : 1) }
    put(new T.Mesh(tube(path, rad, col, 70, 20), mat)); const [cx, cy, cz] = path(1)
    const c = put(new T.Mesh(new T.CircleGeometry(r0 * .95, 24).rotateX(-Math.PI / 2), cap[i % 3])); c.position.set(cx, cy, cz); c.rotation.y = q() * 6
    if (free.has(i)) for (let j = 0; j < 19; j++) { const fr = Math.sqrt((j + .5) / 19) * r0 * .92, fa = j * gold, hgt = .18 + q() * .20 + (j < 7 ? .18 : 0), f = r0 * .205, lx = (q() - .5) * .05, lz = (q() - .5) * .05, fx = cx + Math.cos(fa) * fr, fz = cz + Math.sin(fa) * fr; put(new T.Mesh(tube(t => [fx + lx * t * t + (cx * .22) * t * t * hgt, cy - .04 + t * hgt, fz + lz * t * t + cz * .22 * t * t * hgt], t => t > .97 ? f * .55 : t > .93 ? f * .92 : f, () => [1.25, 1.15, 1.1], 12, 10), mat)); const e = put(new T.Mesh(new T.CircleGeometry(f * .6, 10).rotateX(-Math.PI / 2), cap[1])); e.position.set(fx + lx + cx * .22 * hgt, cy - .039 + hgt, fz + lz + cz * .22 * hgt) }
  }
  // pale skin around the whole muscle, with a cut edge
  const skinMap = streaks('#c9777a', 9, false), skin = put(new T.Mesh(tube(t => { const y = -L * .80 + t * (L * .80 - .42); return [0, y, 0] }, (t, a) => { const y = -L * .80 + t * (L * .80 - .42); return (1.27 + .02 * Math.sin(a * 5) + (t > .97 ? .035 : 0)) * R(y) * (1 + .012 * Math.sin(a * 17)) + .015 }, t => { const k = 1 - ease(.0, .32, t); return [mix(1, 1.25, k), mix(1, 2.0, k), mix(1, 1.8, k)] }, 60, 96), flesh({ map: skinMap, roughness: .5, clearcoat: .3, clearcoatRoughness: .4, envMapIntensity: .7, transparent: true, opacity: .78, side: T.DoubleSide, depthWrite: true }))); skin.castShadow = false
  return G
}

// close-up: fibers along Y, seen from the side. state = {stretch, tear 0..1, swell 0..1, heal 0..1, grow 0..1}
export function fibers({ len = 9, r = .235 } = {}) {
  const G = new T.Group(), map = streaks('#b01d27', 14, true, .5), mat = flesh({ map, bumpMap: map, bumpScale: 4, roughness: .36 }), q = rnd(5), F = [], S = []
  const spots = []; for (let ring = 0; ring < 3; ring++) for (let i = 0, n = ring ? ring * 6 : 1; i < n; i++) { const a = i / n * 6.283 + ring * .2; spots.push([Math.cos(a) * ring * .48, Math.sin(a) * ring * .48]) }
  const TEAR = [[.02, 0], [.80, .95], [-.80, -.95], [.45, -1.9]]                        // [place across the bundle, place along it] of the torn fibers
  const front = spots.map((p, i) => [p, i]).filter(([p]) => p[1] > .2), torn = new Map(); for (const [k, [x, y]] of TEAR.entries()) { const best = front.filter(([, i]) => !torn.has(i)).sort((A, B) => (Math.abs(A[0][0] - x) - A[0][1] * .55) - (Math.abs(B[0][0] - x) - B[0][1] * .55))[0]; torn.set(best[1], { y, k }) }
  for (let i = 0; i < spots.length; i++) {
    const [x, z] = spots[i], ph = q() * 6, th = .93 + q() * .14, hurt = torn.get(i), tint = .85 + q() * .3, wav = t => .016 * Math.sin(t * 2.6 + ph)
    const m = new T.Mesh(tube(t => [0, 0, 0], () => r, null, hurt ? 260 : 44, hurt ? 28 : 18), mat); m.castShadow = m.receiveShadow = true; G.add(m)
    F.push({ m, x, z, ph, th, hurt, tint, wav, jag: Array.from({ length: 28 }, () => q()), key: '' })
    if (hurt) for (let j = 0; j < 9; j++) { const a = q() * 6.283, s = new T.Mesh(tube(() => [0, 0, 0], () => .01, null, 14, 6), mat); s.castShadow = true; G.add(s); S.push({ s, f: F[F.length - 1], a, rr: r * (.35 + q() * .55), side: j % 2 ? 1 : -1, l: .16 + q() * .22, w: .016 + q() * .016, bend: (q() - .5) * .3, whole: j < 2 }) }
  }
  G.tearAt = k => { const f = F.find(f => f.hurt?.k === k); return { x: f.x, z: f.z, y: f.hurt.y, r } }
  G.set = ({ stretch = 0, tear = 0, swell = 0, heal = 0, grow = 0 } = {}) => {
    const fat = (1 + .10 * swell + .30 * grow) * (1 - .06 * stretch), gapOf = f => clamp(tear * 1.5 - f.hurt.k * .16) * (1 - ease(f.hurt.k * .08, .55 + f.hurt.k * .12, heal)), spread = 1 + .10 * swell + .26 * grow
    for (const f of F) {
      const g = f.hurt ? gapOf(f) : 0, key = [fat, g, heal, swell, spread, stretch].map(v => v.toFixed(4)).join(); if (key === f.key) continue; f.key = key
      const Y = t => (t - .5) * len, half = .20 * g, puff = f.hurt ? .10 * swell : 0
      const seam = f.hurt ? ease(.3, .6, heal) * (1 - ease(.75, 1, heal)) : 0
      f.half = half; f.fat = fat; f.sp = spread
      const path = t => { const y = Y(t); return [f.x * spread + f.wav(y), y, f.z * spread + .012 * Math.cos(y * 2 + f.ph)] }
      const rad = (t, a) => { const y = Y(t); let R = r * f.th * fat * (1 + .03 * Math.sin(a * 4 + f.ph)); if (f.hurt) { const d = Math.abs(y - f.hurt.y), j = f.jag[Math.round(a / 6.2832 * 28) % 28], j2 = f.jag[(Math.round(a / 6.2832 * 28) * 5 + (y > f.hurt.y ? 7 : 0)) % 28]; R *= 1 + puff * Math.exp(-(d * d) / .35) + .16 * seam * Math.exp(-(d * d) / .02); if (g > .001) { const e = half * (.55 + .75 * j2); R *= 1 - .30 * g * Math.exp(-(d * d) / .16); R *= .015 + .985 * ease(e, e + .05 + .10 * j, d) } } return R }
      const col = (t, a) => { const y = Y(t), b = f.tint; let c = [b, b * (1 + .5 * swell * .3), b]; if (f.hurt) { const d = Math.abs(y - f.hurt.y), raw = g * Math.exp(-Math.pow(Math.max(0, d - half), 2) / .018), red = swell * Math.exp(-(d * d) / .8) * .5; c = [c[0] + raw * .55 + red * .5 + seam * 1.0 * Math.exp(-(d * d) / .02), c[1] + raw * 1.6 + red * .3 + seam * 4 * Math.exp(-(d * d) / .02), c[2] + raw * 1.4 + seam * 3.4 * Math.exp(-(d * d) / .02)] } return c }
      shape(f.m.geometry, path, rad, col)
    }
    for (const p of S) {                                                                    // loose threads at the torn ends
      const f = p.f, g = gapOf(f); p.s.visible = g > .05; if (!p.s.visible) continue; const y0 = f.hurt.y + p.side * (f.half * .9 + .05), l = p.whole ? 2 * f.half + .14 : p.l * g, bx = f.x * f.sp + f.wav(f.hurt.y) + Math.cos(p.a) * p.rr * f.fat, bz = f.z * f.sp - Math.sin(p.a) * p.rr * f.fat
      shape(p.s.geometry, t => [bx + p.bend * l * t * t * 1.6 + Math.cos(p.a) * .10 * t * t * (p.whole ? 0 : 1), y0 - p.side * l * t, bz - Math.sin(p.a) * .12 * t * t * (p.whole ? 0 : 1)], t => p.w * (p.whole ? 1 - .45 * Math.sin(t * Math.PI) : 1.1 - .85 * t), () => [1.35, 2.2, 2.0])
    }
  }
  G.set(); return G
}

// repair cells: soft pale balls that fly in and settle on a tear
export function crew(n = 20) {
  const G = new T.Group(), q = rnd(33), C = []; const bump = paint(256, 256, (g, w) => { g.fillStyle = '#777'; g.fillRect(0, 0, w, w); for (let i = 0; i < 260; i++) { const x = q() * w, y = q() * w, s = 5 + q() * 13, d = g.createRadialGradient(x, y, 0, x, y, s); d.addColorStop(0, 'rgba(255,255,255,.7)'); d.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = d; g.fillRect(x - s, y - s, 2 * s, 2 * s) } }, { srgb: false })
  const mat = new T.MeshPhysicalMaterial({ color: 0xb8aebb, roughness: .42, clearcoat: .5, clearcoatRoughness: .3, sheen: 1, sheenColor: new T.Color(0x9fc2ff), sheenRoughness: .4, bumpMap: bump, bumpScale: 1.6, emissive: 0x6a4a55, emissiveIntensity: .35 })
  for (let i = 0; i < n; i++) { const geo = new T.IcosahedronGeometry(1, 12), p = geo.attributes.position, a = q() * 9, b = q() * 9; for (let k = 0; k < p.count; k++) { const x = p.getX(k), y = p.getY(k), z = p.getZ(k), s = 1 + .04 * Math.sin(x * 3 + a) * Math.sin(y * 3 + b) + .03 * Math.sin(z * 4 + a + y * 2) + .009 * Math.sin(x * 13 + a) * Math.sin(y * 12 + b) * Math.sin(z * 14); p.setXYZ(k, x * s, y * s, z * s) } geo.computeVertexNormals(); const m = new T.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; G.add(m); C.push({ m, r: .10 + q() * .075, a: q() * 6.283, d: q(), side: q() < .5 ? -1 : 1, o: [(q() - .5) * .62, (q() - .5) * .62], spin: q() * 6 }) }
  // homes = points on the tears, k = 0 (away) .. 1 (settled), t = seconds for the small wobble
  G.at = (homes, k, t) => C.forEach((c, i) => { const h = homes[i % homes.length], e = ease(c.d * .45, c.d * .45 + .55, k), out = 3.4 + c.d * 1.8, hx = h.x + c.o[0] * .75, hy = h.y + c.o[1], hz = h.z + h.r * 1.0 + c.r * .55 - Math.abs(c.o[0]) * .25; c.m.visible = k > 0; const bow = Math.sin(e * Math.PI) * .5; c.m.position.set(mix(hx + Math.abs(Math.cos(c.a)) * out * .75 + .6, hx, e), mix(hy + Math.sin(c.a) * out, hy, e), mix(hz + 1.7, hz, e) + bow * .35 + .02 * Math.sin(t * 3 + i)); c.m.scale.setScalar(c.r * (1 + .04 * Math.sin(t * 5 + i * 2))); c.m.rotation.set(c.spin + t * .5, t * .4 + i, 0) })
  return G
}
