"""Sound mix of a Short: voice, a whoosh on every cut, a pop on every red arrow, the loud click, extra sounds, quiet music. -14 LUFS, needs numpy only."""
import math, re, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'engine'))
from voice import ff, wav_read, wav_write
SR = 48000


def snd(name):
    p = HERE / (name + '.wav')
    if not p.exists(): sys.exit(f'no sound called {name}. There are: ' + ', '.join(sorted(q.stem for q in HERE.glob("*.wav"))))
    return wav_read(p)[0] / .89


def measure(f):
    o = subprocess.run([ff(), '-hide_banner', '-nostats', '-i', str(f), '-af', 'ebur128=peak=true:framelog=quiet', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = o[o.rindex('Summary'):]
    return float(re.search(r'I:\s+(-?[\d.]+|-inf) LUFS', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+|-inf) dBFS', s)[1])


def mix(voice, tl, out, extra=(), big=(), music='music_loop', music_lufs=-24.6, tmp=None):
    """voice: wav of the spoken track, tl: timeline. extra: [[sound, start s, end s or None, dB], ...]. big: shot names that get the big whoosh"""
    T = tl['end']; n = int(round(T * SR)); tmp = Path(tmp or Path(out).parent); fx = np.zeros(n + SR); fr = lambda t: math.ceil(t * 30 - 1e-6) / 30

    def put(y, t, db):
        i = int(round(t * SR))
        if i < 0: y = y[-i:]; i = 0
        j = min(len(fx), i + len(y))
        if j > i: fx[i:j] += y[:j - i] * 10 ** (db / 20)
    for k, (t, nm) in enumerate(tl['shots'][1:]):
        b = nm in big; y = snd('whoosh_big' if b else f'whoosh_{k % 2 + 1}'); put(y, fr(t) - .55 * len(y) / SR, -13.5 if b else -16)      # loudest exactly on the cut
    for k, t in enumerate(sorted(tl['arrows'].values())): put(snd(f'pop_{k % 3 + 1}'), fr(t) + .005, -7)
    for t in tl['clicks']: put(snd('click_loud'), fr(t), 0)
    for nm, a, b, db in extra:
        y = snd(nm)
        if b is not None:                                                        # a loop: fill a..b, soft ends
            m = int((b - a) * SR)
            if m <= 0: continue
            y = np.resize(y, m).copy(); k = min(int(.06 * SR), m // 2); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
        put(y, a, db)
    fx = fx[:n] * 10 ** (3 / 20)
    p = tmp / 'voice_clean.wav'
    subprocess.run([ff(), '-v', 'error', '-y', '-i', str(voice), '-af', 'aresample=48000,highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000', '-ac', '1', '-c:a', 'pcm_s16le', str(p)], check=True)
    v = wav_read(p)[0][:n]; v = np.pad(v, (0, n - len(v)))
    out = Path(out); pre = tmp / 'pre.wav'; m = np.zeros((n, 2))
    if music:
        y = snd(music); m = np.resize(y, (n, 2)) if y.ndim > 1 else np.repeat(np.resize(y, n)[:, None], 2, 1); m = m.copy(); f = np.ones(n); k = int(.9 * SR); f[-k:] = np.linspace(1, 0, k) ** 1.3
        for c in tl['clicks']: a, b = int((fr(c) - .05) * SR), int((fr(c) - .02) * SR); z = int((fr(c) + .36) * SR); a = max(0, a); f[a:b] *= np.linspace(1, 0, max(0, b - a)); f[b:z] = 0; f[z:z + 960] *= np.linspace(0, 1, len(f[z:z + 960]))      # silence around the click makes it hit
        m *= f[:, None]; wav_write(pre, m * .5, SR); m *= 10 ** ((music_lufs - measure(pre)[0]) / 20) * .5
        e = np.sqrt((np.pad(v, (0, -n % 480)).reshape(-1, 480) ** 2).mean(1)); g = np.clip((20 * np.log10(e + 1e-6) + 45) / 15, 0, 1); q = np.zeros(len(g)); y = 0
        for i, x in enumerate(g): a = math.exp(-.01 / (.05 if x > y else .35)); y = a * y + (1 - a) * x; q[i] = y
        m *= (10 ** (-3 * np.interp(np.arange(n), (np.arange(len(q)) + .5) * 480, q) / 20))[:, None]                                    # 3 dB lower under the voice
    x = (v + fx)[:, None] + m; k = int(.10 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; pk = np.abs(x).max(); x *= .98 / pk; wav_write(pre, x, SR); gain = 0.
    for _ in range(6):
        subprocess.run([ff(), '-v', 'error', '-y', '-i', str(pre), '-af', f'volume={gain + 1.7 + 20 * math.log10(pk / .98):.3f}dB,alimiter=limit=0.80:level=false:attack=2:release=60', '-c:a', 'pcm_s16le', str(out)], check=True)
        I, top = measure(out)
        if abs(I + 14) < .08: break
        gain += -14 - I
    return dict(lufs=I, peak=top)
