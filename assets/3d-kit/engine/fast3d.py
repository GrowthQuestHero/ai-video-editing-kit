#!/usr/bin/env python3
"""FAST 3D: one 3D story Short from a script, using the saved templates. Run the steps in this order:
  fast3d.py new <slug> --topic "Click pen" --started 2026-12-22T11:02:12Z    makes the work folder with starter files; the clock starts at the creator's message
  fast3d.py voice <work folder>      the script word for word -> voice.wav, timeline.json (all times come from here)
  fast3d.py look <folder> [shots]    quick check pictures while building (sheet.jpg); "cover" is one of them
  fast3d.py preview <folder>         the one 540p preview, plus sheet.jpg
  fast3d.py final <folder> [--only shot,shot]   the one final render, cover, checks, the 4 files, and how long it all took"""
import argparse, datetime as dt, json, math, os, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
TPL = Path(__file__).resolve().parent.parent
for d in ('engine', '4_captions', '5_sounds', '6_cover'): sys.path.insert(0, str(TPL / d))
import captions, cover as cov, mix as mixer, voice as vo
from render import MAC, render
FPS = 30
snap = lambda t: round(t * FPS) / FPS
load = lambda ep, n: json.loads((ep / n).read_text())
CLOUD_ROOT = Path('/mnt/project-files')


def root():
    """the folder that holds FINISHED_VIDEOS/SHORTS: a folder called DAILY_DROP if there is one, else the project files"""
    for p in TPL.resolve().parents:
        if (p / 'DAILY_DROP').is_dir(): return p / 'DAILY_DROP'
    return CLOUD_ROOT if CLOUD_ROOT.is_dir() else Path.cwd()


class Clock:
    """turns 'tiny hole' into seconds"""
    def __init__(self, words, shots=None): self.W = [(k, w['a'], w['b']) for w in words for k in vo.norm(w['w']).split()]; self.shots = shots or {}
    def __call__(self, x):
        if isinstance(x, (int, float)): return float(x)
        if isinstance(x, list): return self(x[0]) + x[1]                       # ["tiny hole", -0.2]
        if x.startswith('shot:'): return self.shots[x[5:]]                      # start of a shot
        end = x.endswith('>'); x0 = x; x, _, n = x.rstrip('>').partition('#'); n = int(n or 1); q = vo.norm(x).split()        # "tiny hole>" = when it has been said, "click#2" = the second time
        for i in range(len(self.W) - len(q) + 1):
            if [w[0] for w in self.W[i:i + len(q)]] == q:
                n -= 1
                if not n: return self.W[i + len(q) - 1][2] if end else self.W[i][1]
        x = x0
        sys.exit(f'story.json: the script never says "{x}"')


NEPAL = dt.timezone(dt.timedelta(hours=5, minutes=45)); today = lambda: dt.datetime.now(NEPAL).date().isoformat()


def new(a):
    a.slug = a.folder; day = today(); base = Path('/home/user/fast3d') if not MAC and CLOUD_ROOT.is_dir() else root() / 'WORK'; ep = base / f'{day}_{a.slug}'
    if ep.exists(): sys.exit(f'{ep} exists already, use another slug')
    shutil.copytree(TPL / 'new_short', ep); s = load(ep, 'story.json'); s.update(topic=a.topic or a.slug.replace('-', ' ').capitalize(), slug=a.slug, started=a.started or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')); (ep / 'story.json').write_text(json.dumps(s, indent=1, ensure_ascii=False)); print(ep)


def make_voice(ep, a):
    s = load(ep, 'story.json'); script = ' '.join(s['script'].split()); note = []; key = json.dumps([script, s.get('recording'), s.get('voice'), s.get('speed'), s.get('pauses'), s.get('say'), s.get('lang')])
    if (ep / 'voice.json').exists() and load(ep, 'voice.json')['key'] == key: d = load(ep, 'voice.json'); W = d['words']; dur = d['dur']
    else:
        # "say" = the same words spelled for the voice (Devanagari for Roman Hindi or Nepali). The captions keep the spelling of the script
        say = ' '.join((s.get('say') or script).split()); hi = bool(re.search('[\u0900-\u097f]', say)); v, lang = s.get('voice') or 'am_michael', s.get('lang') or ('hi' if hi else 'en-us')
        if hi and v[0] not in 'h': v = 'hm_omega'
        if len(say.split()) != len(script.split()): sys.exit('"say" needs exactly as many words as "script"')
        if s.get('recording'): y, W = vo.recording(ep / s['recording'], say, voice=v, lang=lang)
        else:
            sp = s.get('speed') or 1.1; y, W = vo.speak(say, v, sp, pauses=s.get('pauses'), lang=lang)
            if len(y) / vo.SR > 29.2 and not s.get('speed'): sp = min(1.25, sp * len(y) / vo.SR / 28.8); y, W = vo.speak(say, v, sp, pauses=s.get('pauses'), lang=lang); note.append(f'voice speed {sp:.2f} to stay under 30 s')
        W = [dict(w, w=x) for w, x in zip(W, script.split())] if len(W) == len(script.split()) else W
        if [w['w'] for w in W] != script.split(): sys.exit('the voice does not match the script word for word')
        vo.wav_write(ep / 'voice.wav', y / np.abs(y).max() * .9); dur = len(y) / vo.SR; (ep / 'voice.json').write_text(json.dumps(dict(key=key, words=W, dur=dur)))
    at = Clock(W); end = math.ceil((W[-1]['b'] + s.get('tail', .55)) * FPS) / FPS; SH = []
    for x in s['shots']: t = 0. if not SH else snap(at(x[1]) - (0 if isinstance(x[1], (int, float)) else .06) + (x[2] if len(x) > 2 else 0)); SH.append([t, x[0]])
    for (p, n), (q, m) in zip(SH, SH[1:] + [[end, 'the end']]):
        if q - p < .3: sys.exit(f'shot "{n}" starts at {p:.2f} s and "{m}" at {q:.2f} s: too short or in the wrong order')
        if q - p > 2.05: note.append(f'shot "{n}" lasts {q - p:.2f} s (rule: a new shot every 1 to 2 seconds)')
    st = {n: t for t, n in SH}; at.shots = st; nxt = {n: q for (p, n), (q, _) in zip(SH, SH[1:] + [[end, '']])}; AR = {}
    for n, x in s.get('arrows', {}).items():
        if n not in st: sys.exit(f'arrow on a shot that does not exist: {n}')
        t = at(x); AR[n] = snap(min(max(t, st[n] + .15), nxt[n] - .5))
    tl = dict(shots=SH, arrows=AR, clicks=sorted(snap(at(x)) for x in s.get('clicks', [])), end=end, words=W, script=script, moments={k: at(v) for k, v in s.get('moments', {}).items()}, hook_end=(SH[min(len(s.get('hook_at') or [0, 0]), len(SH) - 1)][0] if s.get('hook') else 0))
    (ep / 'timeline.json').write_text(json.dumps(tl)); G = captions.write(ep / 'captions.ass', tl, s.get('yellow'), s.get('hook'), s.get('hook_at'))
    print(f'{end:.2f} s, {len(SH)} shots, {len(W)} words, captions match the script word for word')
    print('words: ' + ' '.join(f'{w["w"]}@{w["a"]:.2f}' for w in W)); print('shots: ' + ', '.join(f'{n} {t:.2f}' for t, n in SH)); print('captions: ' + ' / '.join(G))
    if end > 30: note.append(f'{end:.1f} s, over 30 s: make it anyway and tell the creator in one line')
    for n in note: print('NOTE', n)
    return s, tl


def sheet(pics, out, w=230, cols=9):
    h = w * 16 // 9; S = Image.new('RGB', (w * min(cols, len(pics)), h * -(-len(pics) // cols)), 'white')
    for i, (f, lab) in enumerate(pics): a = Image.open(f).convert('RGB').resize((w, h), Image.BILINEAR); ImageDraw.Draw(a).text((5, 4), lab, fill='#ff0000', font=ImageFont.truetype(cov.FONT, 15), stroke_width=2, stroke_fill='white'); S.paste(a, (i % cols * w, i // cols * h))
    S.save(out, quality=86)


def burn(ep, src, dst, size):
    subprocess.run([vo.ff(), '-v', 'error', '-y', '-i', src, '-vf', f"scale={size[0]}:{size[1]},ass=captions.ass:fontsdir='{TPL / '4_captions'}'", dst], cwd=ep, check=True)


def pic(ep, items, out, size):
    if any('cover' in i for i in items) or items: return render(ep, items, out, size)


def make_cover(ep, s, size=(1080, 1920), out='cover.jpg'):
    c = s['cover']; m = render(ep, [dict(id='hero.jpg', cover='hero'), dict(id='close.jpg', cover='close'), dict(id='arrow.png', cover='arrow', **cov.ARROW)], ep / 'cover', size, workers=3, quiet=True)
    if len(m) < 3: sys.exit('the cover pictures failed, see ERR above')
    return cov.cover(ep / 'cover/hero.jpg', m['hero.jpg'], ep / 'cover/close.jpg', m['close.jpg'], ep / 'cover/arrow.png', c['words'], ep / out, zoom=c.get('zoom', 1), spin=c.get('spin', 0), key_at=tuple(c.get('key_at', (-.16, .14))))


def look(ep, a):
    s, tl = make_voice(ep, a) if not (ep / 'timeline.json').exists() else (load(ep, 'story.json'), load(ep, 'timeline.json')); want = [x for x in (a.shots or '').split(',') if x]; D = ep / 'look'; E = [t for t, _ in tl['shots'][1:]] + [tl['end']]; P = []
    for (t, n), b in zip(tl['shots'], E):
        if want and n not in want: continue
        for k in ((.12, .5, .95) if want and len(want) < 6 else (.55,)): q = t + max(.02, min((b - t) * k, b - t - .03)); P.append((q, f'{n}_{int(k * 100)}.jpg', f'{n} {q:.2f}'))
    if P: render(ep, [dict(id=i, t=q, fast=1) for q, i, _ in P], D, (540, 960))
    L = [(D / i, l) for _, i, l in P if (D / i).exists()]
    if 'cover' in want or not want:
        bad = make_cover(ep, s); L.append((ep / 'cover.jpg', 'cover'))
        if bad: print('COVER outside the safe box:', bad)
    if L: sheet(L, ep / 'sheet.jpg', 260 if len(L) > 7 else 380, 8 if len(L) > 7 else 7); print(ep / 'sheet.jpg')


def sound(ep, s, tl):
    at = Clock(tl['words'], {n: t for t, n in tl['shots']}); X = [[n, at(p), None if q is None else tl['end'] if q == 'end' else at(q), db] for n, p, q, db in s.get('sounds', [])]
    return mixer.mix(ep / 'voice.wav', tl, ep / 'mix.wav', X, set(s.get('big', [])), s.get('music', 'music_loop'), tmp=ep)


def encode(ep, frames, fps, out, size, crf=18):
    v = ['-c:v', 'h264_videotoolbox', '-b:v', '18M' if size[0] > 600 else '3M', '-allow_sw', '1'] if MAC else ['-c:v', 'libx264', '-preset', 'medium' if size[0] > 600 else 'veryfast', '-crf', str(crf), '-maxrate', '24M', '-bufsize', '24M']
    subprocess.run([vo.ff(), '-v', 'error', '-y', '-framerate', str(fps), '-i', str(frames), '-i', 'mix.wav', '-vf', f"scale={size[0]}:{size[1]}:in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,ass=captions.ass:fontsdir='{TPL / '4_captions'}',format=yuv420p", '-r', str(fps), *v, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', str(out)], cwd=ep, check=True)


def preview(ep, a):
    s, tl = make_voice(ep, a); t0 = time.time(); D = ep / 'pre'; shutil.rmtree(D, ignore_errors=True); n = int(round(tl['end'] * 15))
    render(ep, [dict(id=f'{i:05d}.jpg', t=min(i / 15 + 1e-4, tl['end'] - .01), fast=1) for i in range(n)], D, (540, 960)); r = sound(ep, s, tl); encode(ep, 'pre/%05d.jpg', 15, 'preview_540p.mp4', (540, 960), 23); E = [t for t, _ in tl['shots'][1:]] + [tl['end']]; T = []
    for (t, nm), b in zip(tl['shots'], E): T += [(int(math.ceil(t * 15 - 1e-6)) + 2, nm), (int(b * 15 - 1.2), nm)]
    T = [(max(0, min(n - 1, i)), nm) for i, nm in T]; sel = '+'.join(f'eq(n,{i})' for i in sorted({i for i, _ in T})); Q = ep / 'sh'; shutil.rmtree(Q, ignore_errors=True); Q.mkdir()
    subprocess.run([vo.ff(), '-v', 'error', '-y', '-i', 'preview_540p.mp4', '-vf', f"select='{sel}',scale=270:480", '-fps_mode', 'passthrough', 'sh/%03d.jpg'], cwd=ep, check=True); O = {i: k + 1 for k, i in enumerate(sorted({i for i, _ in T}))}
    sheet([(Q / f'{O[i]:03d}.jpg', f'{nm} {i / 15:.2f}') for i, nm in T], ep / 'sheet.jpg', 200, 12 if len(T) < 37 else 14); glitch(ep, D, tl, 15, '%05d.jpg'); print(f'preview_540p.mp4 and sheet.jpg in {time.time() - t0:.0f} s, sound {r["lufs"]} LUFS')


def glitch(ep, D, tl, fps, pat):
    """looks for single broken frames: black, flat, or nothing like both neighbours"""
    n = int(round(tl['end'] * fps)); cuts = {int(math.ceil(t * fps - 1e-6)) for t, _ in tl['shots']}
    def small(i): im = Image.open(D / (pat % i)); im.draft('RGB', (135, 240)); return np.asarray(im.convert('RGB').resize((54, 96), Image.BILINEAR)).astype(np.int16)
    with ThreadPoolExecutor(4) as ex: F = list(ex.map(small, range(n)))
    bad = []
    for i, f in enumerate(F):
        if f.mean() < 9 or f.std() < 5: bad.append((i, 'empty or black'))
        elif 0 < i < n - 1 and i not in cuts and i + 1 not in cuts and not any(abs(i / fps - c) < .25 for c in tl['clicks']):
            a, b, c = np.abs(f - F[i - 1]).mean(), np.abs(f - F[i + 1]).mean(), np.abs(F[i - 1] - F[i + 1]).mean()
            if min(a, b) > 14 and min(a, b) > 1.8 * c: bad.append((i, 'jumps'))
    print('frame check:', 'all fine' if not bad else 'LOOK AT ' + ', '.join(f'{i / fps:.2f} s ({w})' for i, w in bad[:12])); return bad


def final(ep, a):
    s, tl = make_voice(ep, a); name = s['slug'].replace('-', '_'); day = ep.name[:10] if re.match(r'\d{4}-\d\d-\d\d', ep.name) else today(); out = Path(a.out) if a.out else root() / 'FINISHED_VIDEOS/SHORTS' / f'{day}_{s["slug"]}'; mp4 = out / f'{name}_SHORT_9x16_v1.mp4'
    for f in ('PACKAGE.md', 'CHATGPT_COVER_PROMPT.md'):
        t = (ep / f).read_text()
        if '<' in re.sub(r'<https?://[^>]*>', '', t): sys.exit(f'{f} still has <placeholders>: fill it in first')
    if mp4.exists() or (out / 'cover-FIXED.jpg').exists(): sys.exit(f'{out} already holds a finished Short. Nothing gets overwritten: use a new folder with --out')
    D = ep / 'frames'; D.mkdir(exist_ok=True); n = int(round(tl['end'] * FPS)); only = set((a.only or '').split(',')) - {''}; E = [t for t, _ in tl['shots'][1:]] + [tl['end']]; shot_of = lambda i: next(nm for (t, nm), b in zip(tl['shots'][::-1], E[::-1]) if i / FPS >= t - 1e-6)
    items = [dict(id=f'{i:06d}.jpg', t=i / FPS) for i in range(n) if not only or shot_of(i) in only or not (D / f'{i:06d}.jpg').exists()]; t0 = time.time(); r = sound(ep, s, tl); bad = make_cover(ep, s)
    if bad: print('COVER outside the safe box:', bad)
    print(f'final render: {len(items)} pictures', flush=True); render(ep, items, D); miss = [i for i in range(n) if not (D / f'{i:06d}.jpg').exists()]
    if miss: sys.exit(f'{len(miss)} pictures are missing, first at {miss[0] / FPS:.2f} s')
    t1 = time.time(); g = glitch(ep, D, tl, FPS, '%06d.jpg'); encode(ep, 'frames/%06d.jpg', FPS, 'out.mp4', (1080, 1920)); t2 = time.time()
    p = json.loads(subprocess.run([vo.ff('ffprobe'), '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_read_packets:format=duration,size', '-of', 'json', 'out.mp4'], cwd=ep, capture_output=True, text=True, check=True).stdout); v = next(x for x in p['streams'] if 'width' in x); I, top = mixer.measure(ep / 'out.mp4')
    ok = dict(size=(v['width'], v['height']) == (1080, 1920), fps=v['r_frame_rate'] == '30/1', frames=int(v['nb_read_packets']) == n, sound=any(x['codec_name'] == 'aac' for x in p['streams']), loudness=abs(I + 14) < .6, frames_fine=not g, cover=not bad)
    print(f'{float(p["format"]["duration"]):.2f} s, {v["width"]}x{v["height"]}, {n} frames, {int(p["format"]["size"]) / 1e6:.1f} MB, {I} LUFS, peak {top} dB. render {t1 - t0:.0f} s, encode {t2 - t1:.0f} s'); print('checks:', 'all passed' if all(ok.values()) else 'FAILED ' + ', '.join(k for k, v in ok.items() if not v))
    T = sorted({min(n - 1, int((t + min(.45, (b - t) / 2)) * FPS)) for (t, _), b in zip(tl['shots'], E)}); Q = ep / 'sh'; shutil.rmtree(Q, ignore_errors=True); Q.mkdir(); subprocess.run([vo.ff(), '-v', 'error', '-y', '-i', 'out.mp4', '-vf', "select='" + '+'.join(f'eq(n,{i})' for i in T) + "',scale=270:480", '-fps_mode', 'passthrough', 'sh/%03d.jpg'], cwd=ep, check=True); sheet([(Q / f'{k + 1:03d}.jpg', f'{i / FPS:.2f}') for k, i in enumerate(T)] + [(ep / 'cover.jpg', 'cover')], ep / 'final_sheet.jpg', 230, 11)
    if not all(ok.values()) and not a.force: sys.exit('Not delivered. Fix it (final --only <shot> renders just that shot again), or --force after looking at final_sheet.jpg')
    out.mkdir(parents=True, exist_ok=True)
    for x, y in (('out.mp4', mp4), ('cover.jpg', out / 'cover-FIXED.jpg'), ('PACKAGE.md', out / 'PACKAGE.md'), ('CHATGPT_COVER_PROMPT.md', out / 'CHATGPT_COVER_PROMPT.md')): shutil.copyfile(ep / x, y)
    if out.is_relative_to(root()) and root() not in ep.parents: W = root() / 'WORK' / ep.name; W.mkdir(parents=True, exist_ok=True); [shutil.copyfile(f, W / f.name) for f in ep.iterdir() if f.suffix in ('.js', '.json', '.ass') or f.name == 'voice.wav']
    took(ep); print('delivered:', out); [print(' ', f.name) for f in sorted(out.iterdir())]


def took(ep):
    s = load(ep, 'story.json'); x = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(s['started'].replace('Z', '+00:00'))).total_seconds(); print(f'took {int(x // 60)}:{int(x % 60):02d} since the message came in (target: under 20:00)')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('step', choices=['new', 'voice', 'look', 'preview', 'final', 'took']); p.add_argument('folder'); p.add_argument('shots', nargs='?'); p.add_argument('--topic'); p.add_argument('--started'); p.add_argument('--only'); p.add_argument('--out'); p.add_argument('--force', action='store_true'); a = p.parse_args()
    if a.step == 'new': new(a)
    else: ep = Path(a.folder).resolve(); dict(voice=make_voice, look=look, preview=preview, final=final, took=lambda e, _: took(e))[a.step](ep, a)
