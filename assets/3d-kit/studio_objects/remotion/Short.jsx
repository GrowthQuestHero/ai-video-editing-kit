import React, { useEffect, useRef, useState } from 'react'
import { AbsoluteFill, Audio, Img, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from 'remotion'
import TL from '@work/timeline.json'
import { film } from '@work/film.js'
import { makeStudio } from '../studio/studio.js'

let font; const loadFont = () => font ??= new FontFace('KitFont', `url(${staticFile('Caption.otf')})`).load().then(f => { document.fonts.add(f) })
let kit; const loadKit = canvas => kit ??= loadFont().then(() => { const st = makeStudio(canvas, Number(process.env.KIT_SCALE || 1)); return { st, play: film(st, TL), canvas } })

export const Stage = ({ time, seed }) => {
  const box = useRef(null), [h] = useState(() => delayRender('3D picture', { timeoutInMilliseconds: 170000 })), done = useRef(false)
  useEffect(() => { const c = kit ? null : document.createElement('canvas'); const id = done.current ? delayRender('3D picture', { timeoutInMilliseconds: 170000 }) : h; done.current = true
    loadKit(c).then(k => { if (k.canvas.parentNode !== box.current) { k.canvas.style.cssText = 'width:100%;height:100%;display:block'; box.current.replaceChildren(k.canvas) } k.play(time); k.st.draw(seed); continueRender(id) }).catch(cancelRender) }, [time, seed])
  return <AbsoluteFill ref={box} />
}
const Words = ({ words, size, y = 1335, box = [90, 90] }) => <div style={{ position: 'absolute', top: y, left: box[0], right: box[1], transform: 'translateY(-50%)', textAlign: 'center', fontFamily: 'KitFont', fontSize: size, lineHeight: 1.12, color: '#fff', WebkitTextStroke: `${size * .17}px #0b0b0c`, paintOrder: 'stroke fill', strokeLinejoin: 'round', textShadow: '0 6px 16px rgba(0,0,0,.55)' }}>
  {words.map((w, i) => <span key={i} style={{ color: w.y ? '#ffd400' : '#fff' }}>{(i ? ' ' : '') + w.w}</span>)}</div>

// face cam: timeline.json "face": {shot id: "full" | "circle"}, pictures in <work>/public/face/<frame>.jpg. Full = only the face, circle = bottom left, with the caption to its right
const FaceFull = ({ f, s }) => { const [h] = useState(() => delayRender('font')); useEffect(() => { loadFont().then(() => continueRender(h)).catch(cancelRender) }, [h]); const cut = (TL.punch ?? []).filter(x => f >= x && x > s.a * TL.fps).length % 2, k = (f / TL.fps - s.a) / (s.b - s.a); return <AbsoluteFill><Img src={staticFile(`face/${String(f).padStart(5, '0')}.jpg`)} style={{ width: '100%', height: '100%', transform: `scale(${1 + .04 * k + .07 * cut})`, transformOrigin: '50% 36%' }} /></AbsoluteFill> }
const R = 158, CX = 222, CY = 1385
const FaceCircle = ({ f, s }) => { const u = Math.min(1, (f / TL.fps - s.a) / .22), k = 1 - (1 - u) ** 3 * (1 - 1.6 * u); return <div style={{ position: 'absolute', left: CX - R, top: CY - R, width: 2 * R, height: 2 * R, borderRadius: '50%', overflow: 'hidden', border: '7px solid #fff', boxSizing: 'border-box', boxShadow: '0 12px 34px rgba(0,0,0,.55)', transform: `scale(${k})` }}><Img src={staticFile(`face/${String(f).padStart(5, '0')}.jpg`)} style={{ width: '100%', height: '100%', display: 'block' }} /></div> }

export const Short = () => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps, c = TL.captions.find(c => t >= c.a - 1e-3 && t < c.b - 1e-3), k = c ? Math.min(1, (t - c.a) / .10) : 1, s = TL.shots.find(s => t < s.b - 1e-3) ?? TL.shots.at(-1), face = TL.face?.[s.id], side = face === 'circle'
  const words = c?.words.map((w, i) => ({ ...w, w: i === c.words.length - 1 ? w.w.replace(/[.,]$/, '') : w.w })), long = words ? words.map(w => w.w).join(' ').length : 0, y = side ? CY : 1335, x = side ? 660 : 540
  return <AbsoluteFill style={{ background: '#0c0d0f' }}>{face === 'full' ? <FaceFull f={f} s={s} /> : <Stage time={t} seed={f} />}{side && <FaceCircle f={f} s={s} />}{words && <div style={{ transform: `scale(${.9 + .1 * k})`, transformOrigin: `${x}px ${y}px`, position: 'absolute', inset: 0 }}><Words words={words} size={side ? 84 : Math.min(92, 1420 / Math.max(1, long))} y={y} box={side ? [410, 170] : undefined} /></div>}<Audio src={staticFile('audio.wav')} /></AbsoluteFill>
}
// cover: object + arrow from the film, at most 3 words, everything inside x 174-906, y 220-1440
export const Cover = () => <AbsoluteFill><Stage time={-1} seed={1} /><Words words={[{ w: TL.cover?.[0] ?? 'NOT' }]} size={168} y={330} /><Words words={(TL.cover?.slice(1) ?? ['LACTIC', 'ACID']).map(w => ({ w, y: true }))} size={106} y={490} /></AbsoluteFill>
