"""Sound: whoosh on cuts, pop on arrows, the sounds in story.json, no music. With a voice: mixed to -14 LUFS. Without: effects only, quiet (-20 LUFS).
  python3 sound.py <work folder>"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; KIT = next(p for p in (HERE.parent, Path(os.environ.get('KIT', '/')), Path('/mnt/project-files/ASSETS/library/3D_TEMPLATES')) if (p / '5_sounds/mix.py').exists())
sys.path[:0] = [str(KIT / '5_sounds'), str(KIT / 'engine')]
import mix as mixer
ep = Path(sys.argv[1]).resolve(); s = json.loads((ep / 'story.json').read_text()); tl = json.loads((ep / 'timeline.json').read_text()); W = [w for x in tl['shots'] for w in x['words']]; norm = lambda x: re.sub(r"[^\w']", '', x.lower())
def at(x, end=False):
    if x is None or isinstance(x, (int, float)): return x
    q = [norm(w) for w in x[0].split()]; j = next((j for j in range(len(W)) if [norm(w['w']) for w in W[j:j + len(q)]] == q), None)
    if j is None: sys.exit(f'sound words not in the script: {x[0]}')
    return W[j + len(q) - 1]['b'] if end else W[j]['a']
extra = [(n, at(a), at(b, True), db) for n, a, b, db in s.get('sounds', [])]; v = ep / 'voice.wav'
if not tl['voice']: v = ep / 'silence.wav'; mixer.wav_write(v, np.zeros(int(tl['end'] * 48000)), 48000)
r = mixer.mix(v, dict(end=tl['end'], shots=[[x['a'], x['id']] for x in tl['shots']], arrows={x['id']: x['arrow'] for x in tl['shots'] if 'arrow' in x}, clicks=[]), ep / 'mix.wav', extra, music=None)
if not tl['voice']: (ep / 'mix.wav').replace(ep / 'loud.wav'); subprocess.run([mixer.ff(), '-v', 'error', '-y', '-i', ep / 'loud.wav', '-af', f'volume={-20 - r["lufs"]:.2f}dB', ep / 'mix.wav'], check=True); r = mixer.measure(ep / 'mix.wav')
print(r)
