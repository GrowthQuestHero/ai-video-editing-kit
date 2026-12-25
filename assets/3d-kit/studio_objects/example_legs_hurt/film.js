// One entry per shot: what is on stage, what moves, which camera. t = seconds since the shot began, k = 0..1 through the shot.
import * as T from 'three'
import { smooth } from '@kit/studio/studio.js'
import { arrow, clamp, ease, mix } from '@kit/studio/tools.js'
import { barbell, dust } from '@kit/objects/barbell.js'
import { thigh, fibers, crew } from '@kit/objects/muscle.js'
import { vial } from '@kit/objects/vial.js'
import { gauge } from '@kit/objects/gauge.js'

export function film(studio, TL) {
  const { scene, camera, look } = studio, put = o => { o.visible = false; scene.add(o); return o }, bar = put(barbell()), puff = put(dust()), bottle = put(vial()), dial = put(gauge()), A = arrow(); scene.add(A)
  const meat = put(new T.Group()), mu = thigh(); meat.add(mu); mu.position.set(0, -.2, 0); meat.position.set(-.35, 2.75, 1.2); meat.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), new T.Vector3(-.36, -.30, .80).normalize())
  const strand = put(new T.Group()), fb = fibers(), cells = crew(); strand.add(fb, cells); strand.position.set(0, 3.2, 0); strand.rotation.set(0, 0, 1.33)
  const all = [bar, puff, bottle, dial, meat, strand], homes = [0, 1, 2, 3].map(i => fb.tearAt(i)), world = (g, x, y, z) => { g.updateMatrixWorld(); return new T.Vector3(x, y, z).applyMatrix4(g.matrixWorld).toArray() }
  const word = (s, w, n = 0) => { const q = s.words.filter(x => x.w.toLowerCase().replace(/[^\w']/g, '') === w)[n]; if (!q) return .5 * (s.b - s.a); return q.a - s.a }
  const S = {
    drop: (s, t, k) => { bar.visible = puff.visible = true; const hit = .20, h = t < hit ? .62 * (1 - (t / hit) ** 2) : .075 * Math.abs(Math.sin((t - hit) * 13)) * Math.exp(-(t - hit) * 7); bar.position.y = h; bar.rotation.x = .5 + ease(hit, 1.4, t) * .12; axle(); puff.at(t - hit)
      look({ from: { az: 47, el: 9, d: 12.2 }, to: { az: 43, el: 8, d: 10.0 }, at: [3.35, 1.0, 0], rise: .12, focus: [3.9, 1, .9], blur: 1 }, k); if (t > hit && t < hit + .28) camera.position.y += .035 * Math.sin((t - hit) * 60) * (1 - (t - hit) / .28) },
    vial: (s, t, k) => { bottle.visible = true; const a = word(s, "that's"), lv = 1 - ease(a, s.b - s.a - .5, t); bottle.set(lv); bottle.rotation.y = -.10
      look({ from: { az: -10, el: 9, d: 12.4 }, to: { az: 8, el: 7, d: 10.6 }, at: [.24, 1.36, 0], rise: .15, focus: [0, 1.3, .8] }, k); if (s.arrow) A.aim(camera, [.80, Math.max(.16, .05 + lv * 1.74), .30], 180, .42, s.a + t - s.arrow) },
    inside: (s, t, k) => { meat.visible = true; float(); mu.rotation.y = .1 + .2 * k
      look({ from: { az: 14, el: 4, d: 14.5 }, to: { az: 0, el: 2, d: 11.4 }, at: [.1, 3.05, .5], rise: .13, focus: world(meat, 0, .5, 0), blur: 1.25, edge: .22 }, smooth(0, 1, k) * .75 + k * .25); if (s.arrow) A.aim(camera, world(meat, -.05, .70, .25), -48, .38, s.a + t - s.arrow) },
    tears: (s, t, k) => { strand.visible = true; float(); const a = word(s, 'stretches'), b = word(s, 'tiny') - .12; fb.set({ stretch: ease(a - .5, b, t), tear: clamp((t - b) / .55) }); cells.at(homes, 0, t); fb.scale.y = 1 + .07 * ease(a - .5, b, t)
      look({ from: { az: -13, el: 4, d: 12.2 }, to: { az: 4, el: 8, d: 9.8 }, at: [0, 3.2, .5], rise: .16, focus: world(strand, 0, 0, 1.35), blur: 1.5, edge: .4 }, k); if (s.arrow) A.aim(camera, world(strand, homes[0].x, homes[0].y, homes[0].z + .2), -62, .5, s.a + t - s.arrow) },
    crew: (s, t, k) => { strand.visible = true; float(); const w = word(s, 'swells'), D = s.b - s.a; fb.scale.y = 1.07; fb.set({ stretch: 1 - ease(0, 1, t), tear: 1, swell: ease(w - .9, D - .2, t) }); cells.at(homes, clamp((t + .35) / (word(s, 'crew') + 1.1)), t)
      look({ from: { az: 14, el: 10, d: 10.6 }, to: { az: 2, el: 6, d: 9.6 }, at: [0, 3.2, .5], rise: .165, focus: world(strand, 0, 0, 1.5), blur: 1.5 }, k) },
    gauge: (s, t, k) => { dial.visible = true; const d = word(s, 'day'), v = .93 * ease(.15, d, t) + .012 * Math.sin(t * 34) * ease(d - .2, d, t) * Math.exp(-(Math.max(0, t - d)) * 2.2); dial.set(v, t < d * .42 ? 0 : t < d ? 1 : 2); dial.rotation.y = -.08
      look({ from: { az: -20, el: 8, d: 13 }, to: { az: -7, el: 5, d: 11.6 }, at: [0, 1.52, 0], rise: .14, focus: [0, 1.6, .25], blur: 1.2 }, k); if (s.arrow) { const p = world(dial, ...dial.tip(v)); A.aim(camera, p, -100, .36, s.a + t - s.arrow) } },
    heal: (s, t, k) => { strand.visible = true; float(); const h = word(s, 'heal'), g = word(s, 'grow'), D = s.b - s.a; fb.scale.y = 1; fb.set({ tear: 1, swell: 1 - ease(0, h + .5, t), heal: clamp((t + .12) / (h + .55)), grow: ease(g - .1, word(s, 'thicker') + .35, t) }); cells.at(homes, 1 - ease(h - .1, h + .9, t) * .999, t); if (t > h + .9) cells.children.forEach(c => c.visible = false)
      look({ from: { az: -6, el: 7, d: 10.8 }, to: { az: 9, el: 9, d: 10.6 }, at: [0, 3.2, .5], rise: .17, focus: world(strand, 0, 0, 1.4), blur: 1.4 }, k); if (s.arrow) A.aim(camera, world(strand, homes[0].x * 1.26, homes[0].y, homes[0].z * 1.26 + .28), -62, .5, s.a + t - s.arrow) },
    again: (s, t, k) => { bar.visible = true; bar.position.y = 0; bar.rotation.x = 0; axle()
      look({ from: { az: 66, el: 7, d: 11.4 }, to: { az: 44, el: 9, d: 10.6 }, at: [3.35, 1.0, 0], rise: .12, focus: [3.9, 1, .9], blur: 1 }, k) },
  }
  function float() { studio.wall.receiveShadow = false }                                  // hanging objects throw no shadow on the floor
  function axle() { const a = bar.rotation.x; bar.position.y += 1 - Math.cos(a); bar.position.z = -Math.sin(a) }       // roll about the axle, not the floor
  // pictures for the cover
  const COVER = () => { S.tears(TL.shots.find(s => s.id === 'tears'), 99, .9); look({ from: { az: 2, el: 7, d: 8.6 }, at: [0, 3.2, .6], rise: .0, focus: world(strand, 0, 0, 1.35), blur: 1.5 }, 0); A.aim(camera, world(strand, homes[0].x, homes[0].y, homes[0].z + .2), 58, .58, 1) }
  return time => { all.forEach(o => o.visible = false); A.visible = false; studio.wall.receiveShadow = true; if (time < 0) return COVER(); const s = TL.shots.find(s => time < s.b - 1e-6) ?? TL.shots.at(-1), t = Math.min(time, s.b) - s.a; S[s.id](s, t, t / (s.b - s.a)) }
}
