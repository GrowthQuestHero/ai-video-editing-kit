// Loaded barbell on the floor. 1 unit = 22.5 cm (radius of a big plate). Lies along X, centre at the origin, axle at y = 1.
import * as T from 'three'
import { paint, speckle, rnd, clamp } from '../studio/tools.js'

export function barbell({ number = '25', unit = 'KG', plates = 2 } = {}) {
  const G = new T.Group(), rubberBump = paint(512, 512, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); speckle(g, w, h, 26000, 3, 40, 215, 2.4, .5) }, { srgb: false, repeat: [3, 3] })
  const face = (bump) => paint(1024, 1024, (g, w, h) => {
    const c = w / 2; g.fillStyle = bump ? '#707070' : '#1b1c1e'; g.fillRect(0, 0, w, h); if (!bump) speckle(g, w, h, 30000, 5, 10, 60, 2.5, .5); else speckle(g, w, h, 40000, 6, 70, 150, 2.4, .4)
    g.textAlign = 'center'; g.textBaseline = 'middle'
    for (const [txt, a0, size] of [[number + ' ' + unit, 0, 118], [number + ' ' + unit, Math.PI, 118]]) { g.save(); g.translate(c, c); g.rotate(a0); g.font = `900 ${size}px KitFont, sans-serif`; g.fillStyle = bump ? '#fff' : '#d5d6d6'; g.fillText(txt, 0, -c * .625); g.restore() }
    if (!bump) { const q = rnd(11); g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 240; i++) { const a = q() * 6.283, r = c * (.5 + .48 * Math.sqrt(q())), l = .01 + q() * .09; g.strokeStyle = `rgba(190,188,182,${.03 + q() * .10})`; g.lineWidth = .6 + q() * 2.4; g.beginPath(); g.arc(c, c, r, a, a + l); g.stroke() }     // scuffs
      for (let i = 0; i < 34; i++) { const a = q() * 6.283, r = c * (.55 + .4 * q()), x = c + Math.cos(a) * r, y = c + Math.sin(a) * r, s = 20 + q() * 60, d = g.createRadialGradient(x, y, 0, x, y, s); d.addColorStop(0, `rgba(215,212,205,${.05 + q() * .08})`); d.addColorStop(1, 'rgba(215,212,205,0)'); g.fillStyle = d; g.fillRect(x - s, y - s, 2 * s, 2 * s) } }     // chalk
  }, { srgb: !bump })
  const rubber = new T.MeshStandardMaterial({ color: 0x202124, roughness: .68, bumpMap: rubberBump, bumpScale: 1.4 }), faceMat = new T.MeshStandardMaterial({ map: face(false), bumpMap: face(true), bumpScale: 5, roughness: .62 })
  const brushed = paint(256, 1024, (g, w, h) => { g.fillStyle = '#8a8a8a'; g.fillRect(0, 0, w, h); const q = rnd(2); for (let i = 0; i < 2600; i++) { const v = 90 + q() * 110 | 0; g.fillStyle = `rgba(${v},${v},${v},.35)`; g.fillRect(0, q() * h, w, .6 + q()) } }, { srgb: false, repeat: [1, 1] })
  const steel = new T.MeshStandardMaterial({ color: 0xc9ccd1, metalness: 1, roughness: .55, roughnessMap: brushed }), chrome = new T.MeshStandardMaterial({ color: 0xd9dbde, metalness: 1, roughness: .16 })
  const knurl = paint(256, 256, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = 9; for (let i = -8; i < 17; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + 256, 256); g.moveTo(i * 32, 256); g.lineTo(i * 32 + 256, 0); g.stroke() } }, { srgb: false, repeat: [6, 24] })
  const grip = new T.MeshStandardMaterial({ color: 0xa9adb3, metalness: 1, roughness: .38, bumpMap: knurl, bumpScale: 2.4 })
  const add = (geo, mat, x, side = 1) => { const m = new T.Mesh(geo, mat); m.position.x = x; if (side < 0) m.rotation.y = Math.PI; m.castShadow = m.receiveShadow = true; G.add(m); return m }
  const cyl = (r, l, r2 = r) => new T.CylinderGeometry(r2, r, l, 64, 1).rotateZ(-Math.PI / 2), lathe = p => new T.LatheGeometry(p.map(([r, x]) => new T.Vector2(r, x)), 128).rotateZ(-Math.PI / 2)
  add(cyl(.062, 5.9), grip, 0); add(cyl(.064, .5), chrome, 0)
  // one bumper plate: rounded tread, raised rim, sunken face, steel hub. x = thickness direction
  const t = .15, body = lathe([[.23, -t], [.36, -t], [.40, -t + .03], [.86, -t + .03], [.89, -t], [.955, -t], [.985, -t + .012], [1, -t + .045], [1, t - .045], [.985, t - .012], [.955, t], [.89, t], [.86, t - .03], [.40, t - .03], [.36, t], [.23, t]])
  const disc = new T.RingGeometry(.40, .865, 128, 1); const hub = lathe([[.112, t + .012], [.125, t + .02], [.20, t + .02], [.215, t + .008], [.235, t - .002], [.235, -t + .002], [.215, -t - .008], [.20, -t - .02], [.125, -t - .02], [.112, -t - .012]].reverse())
  for (const s of [-1, 1]) {
    add(lathe([[.062, -.10], [.16, -.10], [.19, -.08], [.19, .02], [.16, .05], [.11, .06]]), chrome, s * 2.98, s)                    // shoulder ring
    add(cyl(.110, 1.95), steel, s * 4.0); add(lathe([[0, .0], [.07, .0], [.10, -.01], [.114, -.03], [.114, -.10]].reverse()), chrome, s * 4.99, s); add(cyl(.045, .02), rubber, s * 4.99)
    for (let i = 0; i < plates; i++) { const x = s * (3.20 + i * .315), turn = i * 1.9 + (s > 0 ? .5 : 0); const b = add(body, rubber, x, s); b.rotation.x = 0; add(hub, steel, x, s)
      for (const f of [-1, 1]) { const d = add(disc, faceMat, x + f * (t - .029)); d.rotation.set(0, f * Math.PI / 2, 0); d.rotateZ(turn); d.castShadow = false } }
    const x = s * (3.20 + plates * .315 - .02); add(lathe([[.112, -.12], [.19, -.12], [.215, -.10], [.215, .10], [.19, .12], [.112, .12]]), steel, x + s * .0, s); const lever = add(new T.BoxGeometry(.2, .07, .16), chrome, x); lever.position.y = .22                                                    // collar
  }
  G.children.forEach(m => m.position.y += 1); return G
}

// chalk and dust when the bar lands. at(k) with k = seconds since the hit
export function dust(n = 46) {
  const soft = paint(128, 128, (g, w) => { const d = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); d.addColorStop(0, 'rgba(255,255,255,.9)'); d.addColorStop(.45, 'rgba(255,255,255,.35)'); d.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = d; g.fillRect(0, 0, w, w) })
  const G = new T.Group(), q = rnd(21), P = []
  for (let i = 0; i < n; i++) { const m = new T.Sprite(new T.SpriteMaterial({ map: soft, color: 0xb9b6b0, transparent: true, opacity: 0, depthWrite: false })); const s = i % 2 ? 1 : -1; P.push({ m, x: s * (3.0 + q() * .8), a: q() * 6.283, v: .5 + q() * 1.5, up: .15 + q() * .6, s: .25 + q() * .5, o: .05 + q() * .11 }); G.add(m) }
  G.at = k => { for (const p of P) { const e = 1 - Math.exp(-2.6 * Math.max(0, k)); p.m.position.set(p.x + Math.cos(p.a) * p.v * e, .05 + p.up * e, Math.sin(p.a) * p.v * e + .3); p.m.scale.setScalar(p.s * (.4 + 2.2 * e)); p.m.material.opacity = k <= 0 ? 0 : p.o * clamp(k / .05) * Math.exp(-1.1 * k) } }
  return G
}
