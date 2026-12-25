"""Original sound effects, synthesised from scratch with numpy.

Nothing here is sampled or copied: every sound is maths (noise, sine waves,
envelopes). Run `python3 reel.py sfx` to (re)build assets/sfx/*.wav.
"""
import wave
from pathlib import Path

import numpy as np

SR = 48000


def _env(n, attack, release, curve=3.0):
    """Attack/release envelope, lengths in samples."""
    e = np.ones(n)
    a = max(1, int(attack))
    r = max(1, int(release))
    e[:a] = np.linspace(0, 1, a) ** 2
    e[-r:] *= np.linspace(1, 0, r) ** curve
    return e


def _one_pole_lowpass(x, cutoff_hz):
    """Lowpass whose cutoff can change per sample (array or float)."""
    cutoff = np.broadcast_to(np.asarray(cutoff_hz, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def _norm(x, peak_db=-3.0):
    p = np.max(np.abs(x)) or 1.0
    return x / p * (10 ** (peak_db / 20))


def whoosh(seconds=0.55, seed=1):
    n = int(SR * seconds)
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    # cutoff sweeps up then down, like air moving past the mic
    sweep = 300 + 5200 * np.sin(np.pi * t) ** 1.6
    body = _one_pole_lowpass(_one_pole_lowpass(noise, sweep), sweep)
    body -= _one_pole_lowpass(body, 120)          # remove rumble
    env = np.sin(np.pi * t) ** 2.2
    return _norm(body * env)


def pop(seconds=0.12):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    freq = 180 + 620 * np.exp(-t * 45)             # quick downward chirp
    phase = 2 * np.pi * np.cumsum(freq) / SR
    tone = np.sin(phase) * np.exp(-t * 38)
    click = np.random.default_rng(2).standard_normal(n) * np.exp(-t * 900) * 0.3
    return _norm(tone + click)


def tick(seconds=0.04):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260)
    x += np.random.default_rng(3).standard_normal(n) * np.exp(-t * 1400) * 0.4
    return _norm(x, -6)


def riser(seconds=1.4):
    n = int(SR * seconds)
    t = np.linspace(0, 1, n)
    rng = np.random.default_rng(4)
    noise = _one_pole_lowpass(rng.standard_normal(n), 400 + 7000 * t ** 2)
    freq = 220 * 2 ** (2.5 * t)                     # rises 2.5 octaves
    tone = np.sin(2 * np.pi * np.cumsum(freq) / SR) * 0.35
    env = t ** 2.4 * _env(n, 10, SR * 0.03, 1)
    return _norm((noise + tone) * env)


def impact(seconds=0.9):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    freq = 42 + 80 * np.exp(-t * 18)
    sub = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 5)
    rng = np.random.default_rng(5)
    crack = _one_pole_lowpass(rng.standard_normal(n), 2500) * np.exp(-t * 30)
    return _norm(np.tanh(1.8 * (sub + 0.6 * crack)))


def ding(seconds=1.1):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for mult, amp, decay in [(1, 1, 3.2), (2.76, 0.45, 5), (5.4, 0.25, 8), (8.9, 0.1, 12)]:
        x += amp * np.sin(2 * np.pi * 1320 * mult * t) * np.exp(-t * decay)
    return _norm(x * _env(n, SR * 0.002, SR * 0.05), -6)


def swipe(seconds=0.28, seed=6):
    """Short, bright whoosh for text entering the frame."""
    n = int(SR * seconds)
    t = np.linspace(0, 1, n)
    noise = np.random.default_rng(seed).standard_normal(n)
    hp = noise - _one_pole_lowpass(noise, 1500)
    body = _one_pole_lowpass(hp, 2000 + 9000 * t)
    return _norm(body * np.sin(np.pi * t ** 0.7) ** 2, -4)


SOUNDS = {
    "whoosh": whoosh,
    "swipe": swipe,
    "pop": pop,
    "tick": tick,
    "riser": riser,
    "impact": impact,
    "ding": ding,
}


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    stereo = np.stack([x, x], axis=1)
    data = (stereo * 32767).astype("<i2").tobytes()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data)


def build_all(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    for name, fn in SOUNDS.items():
        p = out_dir / f"{name}.wav"
        write_wav(p, fn())
        made.append(p)
    return made
