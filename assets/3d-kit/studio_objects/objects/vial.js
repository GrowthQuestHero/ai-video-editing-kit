// Glass bottle with a label and a liquid that drains. Stands on the floor at the origin, about 2.6 high. set(level 0..1)
import * as T from 'three'
import { paint, speckle, rnd } from '../studio/tools.js'
export function vial({ label = ['LACTIC', 'ACID'], liquid = 0xd98a06 } = {}) {
  const G = new T.Group(), lathe = (p, n = 96) => new T.LatheGeometry(p.map(a => new T.Vector2(...a)), n), add = (g, m, y = 0) => { const o = new T.Mesh(g, m); o.position.y = y; o.castShadow = o.receiveShadow = true; G.add(o); return o }
  const glass = new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: .04, metalness: 0, transparent: true, opacity: .13, envMapIntensity: 2.2, clearcoat: 1, side: T.FrontSide, depthWrite: false, specularIntensity: 1 }), inner = glass.clone(); inner.side = T.BackSide; inner.opacity = .10
  const wall = [[.70, 0], [.78, .03], [.82, .10], [.82, 1.72], [.78, 1.88], [.62, 2.02], [.42, 2.10], [.36, 2.16], [.36, 2.40], [.42, 2.42], [.42, 2.50]]
  const a = add(lathe(wall), inner); a.renderOrder = 1; a.castShadow = false; const b = add(lathe(wall), glass); b.renderOrder = 4; b.castShadow = false
  const steel = new T.MeshStandardMaterial({ color: 0xc4c7cc, metalness: 1, roughness: .3 }); add(new T.CylinderGeometry(.47, .47, .34, 96), steel, 2.56); for (let i = 0; i < 60; i++) { const r = add(new T.BoxGeometry(.018, .26, .022), steel, 2.56); const t = i / 60 * 6.283; r.position.x = Math.cos(t) * .472; r.position.z = Math.sin(t) * .472; r.rotation.y = -t }
  const wet = new T.MeshPhysicalMaterial({ color: liquid, roughness: .12, clearcoat: 1, emissive: liquid, emissiveIntensity: .10, transparent: true, opacity: .93 }), body = add(new T.CylinderGeometry(.765, .765, 1, 96), wet), top = add(new T.CircleGeometry(.765, 96).rotateX(-Math.PI / 2), new T.MeshPhysicalMaterial({ color: 0xd99a18, roughness: .08, clearcoat: 1, emissive: liquid, emissiveIntensity: .12 })); body.renderOrder = 2; top.renderOrder = 3
  const map = paint(2048, 768, (g, w, h) => { g.fillStyle = '#e9e6de'; g.fillRect(0, 0, w, h); speckle(g, w, h, 9000, 3, 150, 220, 3, .35); g.fillStyle = '#17181a'; g.fillRect(0, 34, w, 14); g.fillRect(0, h - 48, w, 14); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 250px KitFont, sans-serif'; label.forEach((t, i) => g.fillText(t, w / 2, h / 2 + (i - (label.length - 1) / 2) * 262 + 12)) })
  const lab = add(new T.CylinderGeometry(.828, .828, .92, 96, 1, true, -1.35, 2.7), new T.MeshStandardMaterial({ map, roughness: .7, side: T.DoubleSide }), .80); lab.renderOrder = 5
  G.set = level => { const h = Math.max(.012, level * 1.74); body.scale.y = h; body.position.y = .05 + h / 2; top.position.y = .052 + h; body.visible = top.visible = level > .004 }
  G.set(1); return G
}
