"""story.json -> timeline.json. All times in the Short come from here.
  python3 timing.py <work folder>
No recording yet: a guide reading sets the pace, stretched to `length` seconds, and the video has no voice.
"recording": "file.m4a" in story.json: pauses get cut, words are found in the recording, and every shot, arrow and caption moves to them."""
import json, math, re, sys
from pathlib import Path
import os
HERE = Path(__file__).resolve().parent
KIT = next((p for p in (HERE.parent, Path(os.environ.get('KIT', '/')), Path('/mnt/project-files/ASSETS/library/3D_TEMPLATES')) if (p / 'engine/voice.py').exists()), None)
if not KIT: sys.exit('3D_TEMPLATES not found: set KIT to its folder')
sys.path.insert(0, str(KIT / 'engine'))
import voice as vo
FPS = 30; ep = Path(sys.argv[1]).resolve(); s = json.loads((ep / 'story.json').read_text())
clean = lambda x: ' '.join(re.sub(r'[|*]', ' ', x).split())
script = ' '.join(clean(x['say']) for x in s['shots']); n = len(script.split())
if s.get('recording'): y, W = vo.recording(ep / s['recording'], script); k = 1; vo.wav_write(ep / 'voice.wav', y / abs(y).max() * .9)
else: y, W = vo.speak(script, 'am_michael', 1.0, gap=.22); k = (s['length'] - .7) / (len(y) / vo.SR)
if len(W) != n: sys.exit(f'{len(W)} words timed, {n} words in the script')
W = [dict(w=t, a=w['a'] * k, b=w['b'] * k) for w, t in zip(W, script.split())]
end = math.ceil((W[-1]['b'] + .7) * FPS) / FPS; i = 0; shots = []; caps = []
norm = lambda x: re.sub(r"[^\w' ]", '', x.lower())
for x in s['shots']:
    m = len(clean(x['say']).split()); mine = W[i:i + m]; a = 0 if not shots else round((mine[0]['a'] - .10) * FPS) / FPS; sh = dict(id=x['id'], a=a)
    if x.get('arrow'):
        q = norm(x['arrow']).split(); t = [norm(w['w']) for w in mine]; j = next((j for j in range(m) if t[j:j + len(q)] == q), None)
        if j is None: sys.exit(f'arrow words not found in shot {x["id"]}')
        sh['arrow'] = mine[j]['a']
    j = i; yellow = False
    for g in x['say'].split('|'):
        ws = g.split(); out = []
        for w in ws:
            if w.startswith('*'): yellow = True
            out.append(dict(w=w.strip('*'), y=yellow))
            if w.endswith('*'): yellow = False
        caps.append(dict(words=out, a=a if j == i else W[j]['a'])); j += len(ws)
    sh['words'] = [dict(w=w['w'], a=w['a'], b=w['b']) for w in mine]; shots.append(sh); i += m
for p, q in zip(shots, shots[1:]): p['b'] = q['a']
shots[-1]['b'] = end; caps[0]['a'] = 0
for p, q in zip(caps, caps[1:]): p['b'] = q['a']
caps[-1]['b'] = end
(ep / 'timeline.json').write_text(json.dumps(dict(fps=FPS, end=end, voice=bool(s.get('recording')), shots=shots, captions=caps, cover=s.get('cover')), indent=1))
print(f'{end:.2f} s, {n} words, ' + ', '.join(f"{x['id']} {x['b'] - x['a']:.1f}" for x in shots))
