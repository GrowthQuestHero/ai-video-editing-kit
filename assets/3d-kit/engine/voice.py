"""Voice for a FAST 3D Short, plus the exact time of every word.
Default voice: Kokoro am_michael, the one from the gas pump Short (free, runs offline, Apache 2.0).
If story.json has "recording": "file.m4a", the creator's own reading is used instead; the AI voice then only serves to find the words.
The script is read word for word. Pauses are shortened, words never."""
import re, subprocess, sys, wave
from pathlib import Path
import numpy as np
SR = 24000
MODEL = [Path(__file__).resolve().parent / 'voice_model', Path('/tmp/tts')]


def wav_write(p, y, sr=SR):
    with wave.open(str(p), 'wb') as w: w.setnchannels(1 if y.ndim == 1 else y.shape[1]); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())


def wav_read(p):
    with wave.open(str(p)) as w: y = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768; c = w.getnchannels(); return (y if c == 1 else y.reshape(-1, c)), w.getframerate()


def lines_of(script): return [l for l in re.split(r'(?<=[.!?…।])["”’\')]*\s+', ' '.join(script.split())) if l]


class Speaker:
    def __init__(self, voice='am_michael', lang='en-us'):
        try: from kokoro_onnx import Kokoro
        except ImportError: sys.exit('The AI voice is not installed here. Cloud: run engine/setup_cloud.sh. Mac: use a recording ("recording" in story.json) or run FAST 3D in the Claude project.')
        d = next((d for d in MODEL if (d / 'kokoro-v1.0-timed.onnx').exists()), None)
        if not d: sys.exit('Voice model missing: run engine/setup_cloud.sh')
        self.k = Kokoro(str(d / 'kokoro-v1.0-timed.onnx'), str(d / 'voices-v1.0.bin')); self.voice, self.lang = voice, lang

    def line(self, text, speed):
        """-> audio, [[word, start, end], ...]"""
        y, sr, tm = self.k.create_timed(text, self.voice, speed=speed, lang=self.lang, sentence_pause=0, clause_pause=0)
        clean = lambda s: re.sub(r'[^\w]', '', s.replace('ˈ', '').replace('ˌ', '').replace('ː', ''))
        G, cur = [], []
        for x in list(tm) + [None]:
            if x is None or x.phoneme == ' ':
                q = [z for z in cur if re.search(r'\w', z.phoneme) or z.phoneme in 'ˈˌː']
                if any(clean(z.phoneme) for z in q): G.append(q)
                cur = []
            else: cur.append(x)
        W = text.split(); P = [clean(self.k.tokenizer.phonemize(w, self.lang)) or '?' for w in W]; gs = [clean(''.join(z.phoneme for z in g)) for g in G]
        # match spoken groups to written words ("in the" can be one group, "1926" can be several)
        inf = 1e9; n, m = len(gs), len(W); B = [[(inf, None)] * (m + 1) for _ in range(n + 1)]; B[0][0] = (0, None)
        for i in range(n + 1):
            for j in range(m + 1):
                c = B[i][j][0]
                if c >= inf: continue
                for a, b in [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1), (0, 1)]:
                    if i + a > n or j + b > m: continue
                    s, t = ''.join(gs[i:i + a]), ''.join(P[j:j + b]); k = c + (len(t) + 3 if a == 0 else dist(s, t) + .2 * (a + b - 2))
                    if k < B[i + a][j + b][0]: B[i + a][j + b] = (k, (a, b))
        out, i, j = [], n, m; steps = []
        while i or j:
            if B[i][j][1] is None: raise SystemExit(f'could not match the voice to the words in: {text}')
            a, b = B[i][j][1]; steps.append((i - a, a, j - b, b)); i -= a; j -= b
        for i, a, j, b in steps[::-1]:
            ph = [z for g in G[i:i + a] for z in g]
            if not ph: e = out[-1][2] if out else 0; out.append([W[j], e, e]); continue
            tot = sum(len(P[q]) for q in range(j, j + b)); u = 0
            for q in range(j, j + b):
                v = u + len(P[q]); A, Z = ph[min(len(ph) - 1, round(u / tot * len(ph)))], ph[max(0, round(v / tot * len(ph)) - 1)]; out.append([W[q], A.start, Z.end]); u = v
        return np.asarray(y, float), out


def dist(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]


def hush(r):
    """below this a moment counts as silence: follows the room noise of a recording"""
    hi = np.percentile(r, 95); return max(.004, .03 * hi, min(2.4 * np.percentile(r, 6), .14 * hi))


def level(y, h=240): n = len(y) // h; return np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)


def tighten(y, words, keep, floor=None):
    """Shorten every silence inside y to `keep` seconds and move the word times along."""
    r = level(y); q = r < (floor or hush(r)); cuts = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if i > 0 and j < len(q) and (j - i) * .01 > keep + .03: m = keep / 2; cuts.append((i * .01 + m, j * .01 - m))
            i = j
        else: i += 1
    out, p = [], 0; f = int(.004 * SR)
    for a, b in cuts:
        s = y[p:int(a * SR)].copy(); s[-f:] *= np.linspace(1, 0, f)
        if out: s[:f] *= np.linspace(0, 1, f)
        out.append(s); p = int(b * SR)
    s = y[p:].copy()
    if out: s[:f] *= np.linspace(0, 1, f)
    out.append(s); mv = lambda t: t - sum(min(t, b) - a for a, b in cuts if t > a)
    return np.concatenate(out), [[w, mv(a), mv(b)] for w, a, b in words]


def edges(y, thr): nz = np.where(np.abs(y) > thr)[0]; return max(0, nz[0] - int(.004 * SR)), min(len(y), nz[-1] + int(.035 * SR))


def speak(script, voice='am_michael', speed=1.1, gap=.13, pauses=None, lang='en-us'):
    """-> audio, words [{w,a,b,line}]. pauses = {"word or phrase": extra seconds of silence after it (end of a sentence only)}"""
    sp = Speaker(voice, lang); L = lines_of(script); Y, W, t = [], [], 0.
    for n, l in enumerate(L):
        y, w = sp.line(l, speed); a, b = edges(y, .01); y = y[a:b]; w = [[x, max(0, p - a / SR), min(len(y) / SR, q - a / SR)] for x, p, q in w]; y, w = tighten(y, w, .12)
        for x, p, q in w: W.append(dict(w=x, a=round(t + p, 3), b=round(t + q, 3), line=n))
        extra = sum(v for k, v in (pauses or {}).items() if norm(l).endswith(norm(k))); g = gap + extra if n + 1 < len(L) else 0
        Y += [y, np.zeros(int(g * SR))]; t += len(y) / SR + g
    return np.concatenate(Y), W


norm = lambda s: ' '.join(re.sub(r"[^\w' ]+", ' ', s.lower().replace('’', "'")).split())


def feats(y):
    """log-mel picture of the sound, 10 ms steps, made independent of loudness and room"""
    n, h = 600, 240; y = np.append(y[0], y[1:] - .95 * y[:-1]); y = np.pad(y, (n // 2, n)); k = (len(y) - n) // h; X = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y, n)[::h][:k] * np.hanning(n), 1024)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700); m = np.linspace(mel(120), mel(7600), 28); f = np.fft.rfftfreq(1024, 1 / SR); F = np.stack([np.clip(np.minimum((mel(f) - a) / (b - a), (c - mel(f)) / (c - b)), 0, 1) for a, b, c in zip(m, m[1:], m[2:])])
    L = np.log(X @ F.T + 1e-7); lo = np.percentile(L, 10, axis=0); L = np.maximum(L - lo, 0); L = (L - L.mean(0)) / (L.std(0) + 1e-6); D = np.vstack([L[:1] * 0, np.diff(L, axis=0)]); return np.hstack([L, 1.5 * D]).astype(np.float32)


def align(ref, words, rec):
    """Find the words of `rec` (the creator's recording) by stretching the AI reading onto it (dynamic time warping)."""
    A, B = feats(ref), feats(rec); n, m = len(A), len(B); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-6; B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-6
    C = 1 - A @ B.T; quiet = level(rec); quiet = np.pad(quiet, (0, max(0, m - len(quiet))))[:m] < hush(quiet); C[:, quiet] = np.minimum(C[:, quiet], .55)
    stay = np.where(quiet[None, :], .17, C + .12); D = np.full((n + 1, m + 1), 1e9, np.float32); D[0, 0] = 0; D[0, 1:] = np.cumsum(np.where(quiet, .02, .6)); bt = np.zeros((n + 1, m + 1), np.uint8)
    for s in range(2, n + m + 1):                                               # diagonal by diagonal, so numpy does the work: about 1 s for 40 s of speech
        i = np.arange(max(1, s - m), min(n, s - 1) + 1); j = s - i; c = C[i - 1, j - 1]; X = np.stack([D[i - 1, j - 1] + c, D[i - 1, j] + .25 + c, D[i, j - 1] + stay[i - 1, j - 1]]); k = X.argmin(0); D[i, j] = X[k, np.arange(len(i))]; bt[i, j] = k
    left = np.cumsum(~quiet[::-1])[::-1] - ~quiet; j = int(np.argmin(D[n, 1:] + .5 * left)) + 1            # leaving speech out at the end costs, but extra takes after the script may stay out
    if left[j - 1] > 30: print(f'NOTE {left[j - 1] / 100:.1f} s of speech after the script was left out (extra takes?)')
    i = n; first = np.zeros(n + 1); last = np.zeros(n + 1)
    while i > 0:
        if not last[i]: last[i] = j
        first[i] = j; s = bt[i, j]
        if s == 2: j -= 1
        elif s == 1: i -= 1
        else: i -= 1; j -= 1
        if j < 1: j = 1
    at = lambda t, f: float(f[min(n, max(1, int(round(t * 100)) + 1))] - 1) * .01
    W = [[w['w'], at(w['a'], last), at(w['b'], first)] for w in words]
    for q in W: q[2] = max(q[2], q[1] + .05)
    talk = ~quiet; t = np.arange(m) / 100                                       # does every bit of speech belong to a word?
    for _, a, b in W: talk[(t > a - .10) & (t < b + .15)] = False
    lost = talk[int(W[0][1] * 100):int(W[-1][2] * 100)].sum() / 100; odd = [w for (w, a, b), r in zip(W, words) if b - a > 2.6 * (r['b'] - r['a']) + .25]
    if lost > .8 or len(odd) > 2: print(f'NOTE check the word times: {lost:.1f} s of speech without a word, stretched words: {odd[:6]}')
    return W


def recording(path, script, gap=.16, voice='am_michael', lang='en-us'):
    raw = subprocess.run([ff(), '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(SR), '-af', 'highpass=f=75,' + ','.join(f'bandreject=f={f}:width_type=h:width=9' for f in (165, 247.5, 330)), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, '<i2').astype(float) / 32768                       # the three notches take out the hum of the room
    y *= .7 / (np.percentile(np.abs(y), 99.9) + 1e-9); ref, rw = speak(script, voice, lang=lang); W = align(ref, rw, y)
    a, b = max(0, W[0][1] - .03), min(len(y) / SR, W[-1][2] + .12); y = y[int(a * SR):int(b * SR)]; W = [[w, max(0, p - a), q - a] for w, p, q in W]; y, W = tighten(y, W, gap)
    return y, [dict(w=w, a=round(p, 3), b=round(q, 3), line=r['line']) for (w, p, q), r in zip(W, rw)]


def ff(tool='ffmpeg'):
    import shutil
    for p in (f'/opt/homebrew/opt/ffmpeg-full/bin/{tool}', shutil.which(tool)):
        if p and Path(p).exists(): return p
    sys.exit(tool + ' not found')
