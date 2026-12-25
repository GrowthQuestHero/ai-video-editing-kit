// node render.mjs <work folder> stills 0.5,3.2,... | cover | final     (run from a folder that has the node_modules of package.json)
import path from 'node:path'; import os from 'node:os'; import fs from 'node:fs'; import { createRequire } from 'node:module'; import { createHash } from 'node:crypto'; import { execFileSync } from 'node:child_process'
const req = createRequire(path.join(process.cwd(), 'x.js')), { bundle } = req('@remotion/bundler'), R = req('@remotion/renderer')
const [work, what = 'stills', list = ''] = process.argv.slice(2), W = path.resolve(work), HERE = path.dirname(new URL(import.meta.url).pathname), mac = process.platform === 'darwin', nm = path.join(process.cwd(), 'node_modules')
const pub = path.join(W, 'public'); fs.mkdirSync(pub, { recursive: true }); fs.copyFileSync(path.join(HERE, 'remotion/Caption.otf'), path.join(pub, 'Caption.otf')); if (fs.existsSync(path.join(W, 'mix.wav'))) fs.copyFileSync(path.join(W, 'mix.wav'), path.join(pub, 'audio.wav'))
const t0 = Date.now(), serveUrl = await bundle({ entryPoint: path.join(HERE, 'remotion/index.jsx'), publicDir: pub, webpackOverride: c => ({ ...c, cache: false, resolve: { ...c.resolve, symlinks: false, modules: [nm, 'node_modules'], alias: { ...c.resolve?.alias, '@work': W, '@kit': HERE } }, resolveLoader: { ...c.resolveLoader, modules: [nm, 'node_modules'] } }) })
const chromiumOptions = { gl: mac ? 'angle' : 'swangle', enableMultiProcessOnLinux: true }, browserExecutable = mac ? undefined : (process.env.SHELL_CHROME || path.join(os.homedir(), 'chs/chrome-headless-shell-linux64/chrome-headless-shell')), base = { serveUrl, chromiumOptions, browserExecutable, chromeMode: mac ? 'chrome-for-testing' : 'headless-shell', timeoutInMilliseconds: 180000, logLevel: 'error' }
const say = m => console.log(m, ((Date.now() - t0) / 1000).toFixed(0) + ' s')
if (what === 'final') {
  // rendered in parts of 5 s, kept in <work>/parts/<fingerprint>: a stopped render continues where it was, and any change starts fresh
  const composition = await R.selectComposition({ ...base, id: 'Short' }), N = composition.durationInFrames, range = list ? list.split('-').map(Number) : [0, N - 1], STEP = 150
  const files = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.name.startsWith('example_') ? [] : e.isDirectory() ? files(path.join(d, e.name)) : /\.jsx?$/.test(e.name) ? [path.join(d, e.name)] : [])
  const h = createHash('md5'); [...files(HERE).sort(), path.join(W, 'timeline.json'), path.join(W, 'film.js')].forEach(f => h.update(fs.readFileSync(f))); const dir = path.join(W, 'parts', h.digest('hex').slice(0, 8)); fs.mkdirSync(dir, { recursive: true })
  const parts = []; for (let a = range[0]; a <= range[1]; a += STEP) {
    const b = Math.min(a + STEP - 1, range[1]), out = path.join(dir, `${String(a).padStart(5, '0')}-${String(b).padStart(5, '0')}.mp4`), tmp = out.replace('.mp4', '.tmp.mp4'); parts.push(out); if (fs.existsSync(out)) continue; let last = 0
    await R.renderMedia({ ...base, composition, frameRange: [a, b], muted: true, codec: 'h264', hardwareAcceleration: mac ? 'required' : 'disable', ...(mac ? { videoBitrate: '16M' } : { crf: 17 }), pixelFormat: 'yuv420p', colorSpace: 'bt709', imageFormat: 'jpeg', jpegQuality: 95, concurrency: mac ? 1 : 4, outputLocation: tmp, onProgress: p => { if (Date.now() - last > 20000) { last = Date.now(); say(`${a + p.renderedFrames}/${N}`) } } }); fs.renameSync(tmp, out)
  }
  fs.writeFileSync(path.join(dir, 'list.txt'), parts.map(p => `file '${p}'`).join('\n')); execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'list.txt'), '-ss', String(range[0] / composition.fps), '-i', path.join(pub, 'audio.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', path.join(W, 'out.mp4')]); say('out.mp4')
} else {
  const id = what === 'cover' ? 'Cover' : 'Short', composition = await R.selectComposition({ ...base, id }), T = what === 'cover' ? [0] : list.split(',').map(Number), out = path.join(W, 'stills'); fs.mkdirSync(out, { recursive: true })
  const q = [...T]; await Promise.all(Array.from({ length: Math.min(3, q.length) }, async () => { while (q.length) { const t = q.shift(); await R.renderStill({ ...base, composition, frame: Math.round(t * 30), output: what === 'cover' ? path.join(W, 'cover.jpg') : path.join(out, t.toFixed(2).padStart(5, '0') + '.jpg'), imageFormat: 'jpeg', jpegQuality: 95, scale: Number(process.env.STILL || 1) }) } })); say('done')
}
process.exit(0)
