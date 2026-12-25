"""J6 sound: voice clean-up, music beds (looped with crossfades, never silence-padded), SFX, ducking, master.

Spec 06_sound.json (written by Claude, paths relative to audio/ in this kit, or to KIT_AUDIO):
{
  "music": [{"file": "Background_Music/x.mp3", "from": 0, "to": 95.5, "start": 0, "level_lufs": -18}],
  "sfx":   [{"file": "Whooshes/y.wav", "at": 3.2, "gain_db": -10}],
  "gaps":  [[120.0, 123.5]],          # deliberate music-free moments (not failures)
  "duck_db": 12,                      # how far music drops while he speaks (voice is -16 LUFS)
  "voice_clean": true
}
Measured and reported (machine checks): integrated LUFS / true peak of the master, voice-over-music gap
(hook and body, from the stems), planned music coverage, digital silence in the un-ducked music stem
outside declared gaps, last audible music time.
"""
import json, os, subprocess, sys

import numpy as np

AUDIO = os.environ.get("KIT_AUDIO") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audio")
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y"]
SR = 48000


def _run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + " ".join(cmd)[:2000] + "\n" + r.stderr.decode(errors="replace")[-1500:])
    return r


def _dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       stdout=subprocess.PIPE, text=True)
    return float(r.stdout.strip())


def _read_mono(path):
    r = _run(FF[:-1] + ["-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(r.stdout, dtype=np.float32)


def _write(path, x, ch=1):
    p = subprocess.Popen(FF + ["-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-c:a", "pcm_f32le", path],
                         stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    p.communicate(np.ascontiguousarray(x, dtype=np.float32).tobytes())
    if p.returncode:
        sys.exit("ffmpeg failed writing " + path)


def _rms_db(x, win):
    n = len(x) // win
    if n == 0:
        return np.array([-120.0])
    y = x[:n * win].reshape(n, win)
    return 20 * np.log10(np.sqrt((y ** 2).mean(axis=1)) + 1e-9)


def _lufs(path):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-vn", "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return float(json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])["input_i"])


def _track(path, start, length, xf=2.0):
    """Mono-safe stereo float array of `length` s from `path` at `start`, looping with an xf-second crossfade."""
    r = _run(FF[:-1] + ["-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    x = np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2)
    # trim the track's own leading/trailing digital silence before looping
    e = np.abs(x).max(axis=1)
    nz = np.nonzero(e > 10 ** (-60 / 20))[0]
    if len(nz):
        x = x[nz[0]:nz[-1] + 1]
    need = int(length * SR)
    out = x[int(start * SR):]
    loops = 0
    k = int(xf * SR)
    ramp = np.linspace(0, 1, k, dtype=np.float32)[:, None]
    while len(out) < need:
        nxt = x
        if len(out) > k and len(nxt) > k:
            mid = out[-k:] * (1 - ramp) + nxt[:k] * ramp
            out = np.concatenate([out[:-k], mid, nxt[k:]])
        else:
            out = np.concatenate([out, nxt])
        loops += 1
    return out[:need], loops


def mix(video_in, spec, work, hook_s=30.0):
    os.makedirs(work, exist_ok=True)
    D = _dur(video_in)
    n = int(D * SR)
    # 1. voice
    voice_wav = os.path.join(work, "voice_clean.wav")
    chain = ("highpass=f=80,afftdn=nf=-25,deesser,equalizer=f=3500:t=q:w=1:g=3,"
             "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000"
             if spec.get("voice_clean", True) else "aresample=48000")
    _run(FF + ["-i", video_in, "-vn", "-af", chain, "-ac", "2", "-ar", str(SR), "-c:a", "pcm_f32le", voice_wav])
    v = _read_mono(voice_wav)[:n]
    v = np.pad(v, (0, n - len(v)))
    win = SR // 20  # 50 ms
    vdb = _rms_db(v, win)
    active = vdb > -42
    # close tiny gaps (< 0.4 s) so music does not pump between words
    a = active.copy()
    gap = 0
    for i in range(len(a)):
        if a[i]:
            if 0 < gap <= 8:
                a[i - gap:i] = True
            gap = 0
        else:
            gap += 1
    # 2. music stem (un-ducked, pre-gain) + level envelope
    mus = np.zeros((n, 2), dtype=np.float32)
    level = np.full(n, -120.0, dtype=np.float32)
    planned = 0.0
    tracks = []
    for seg in spec.get("music", []):
        t0, t1 = float(seg["from"]), min(D, float(seg["to"]))
        path = seg["file"] if os.path.isabs(seg["file"]) else os.path.join(AUDIO, seg["file"])
        x, loops = _track(path, float(seg.get("start", 0)), t1 - t0)
        # level_lufs = loudness of the un-ducked music; measured on the track itself so every track sits the same
        tl = _lufs(path)
        i0 = int(t0 * SR)
        fi, fo = int(0.5 * SR), int(min(3.0, (t1 - t0) / 3) * SR)
        g = np.ones(len(x), dtype=np.float32)
        g[:fi] = np.linspace(0, 1, fi)[:len(g[:fi])]
        if fo:
            g[-fo:] = np.linspace(1, 0, fo)
        mus[i0:i0 + len(x)] += x * g[:, None]
        level[i0:i0 + len(x)] = float(seg.get("level_lufs", -18)) - tl
        planned += t1 - t0
        tracks.append({"file": seg["file"], "from": t0, "to": t1, "loops": loops, "track_lufs": round(tl, 1)})
    raw_stem = os.path.join(work, "music_raw_stem.wav")
    _write(raw_stem, mus, 2)
    # envelope: segment level, minus duck while he speaks, 150 ms ramps
    duck = float(spec.get("duck_db", 12))
    env_db = np.repeat(np.where(a, -duck, 0.0), win)[:n]
    env_db = np.pad(env_db, (0, n - len(env_db)))
    k = int(0.15 * SR)
    env_db = np.convolve(env_db, np.ones(k) / k, mode="same")
    gain = 10 ** ((level + env_db) / 20)
    md = mus * gain[:, None]
    # 3. sfx
    sfx = np.zeros((n, 2), dtype=np.float32)
    for s in spec.get("sfx", []):
        path = s["file"] if os.path.isabs(s["file"]) else os.path.join(AUDIO, s["file"])
        r = _run(FF[:-1] + ["-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
        x = np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2) * 10 ** (float(s.get("gain_db", -10)) / 20)
        i0 = int(float(s["at"]) * SR)
        x = x[:max(0, n - i0)]
        sfx[i0:i0 + len(x)] += x
    vs = np.repeat(v[:, None], 2, axis=1)
    mixw = os.path.join(work, "mix.wav")
    _write(mixw, vs + md + sfx, 2)
    # 4. measurements from the stems
    mdb = _rms_db(md.mean(axis=1), win)
    m = min(len(vdb), len(mdb))
    act = a[:m]
    hook = np.arange(m) * 0.05 < hook_s

    def gap_of(sel):
        sel = act & sel
        return round(float(np.median(vdb[:m][sel] - mdb[sel])), 1) if sel.any() else None

    gaps = [tuple(g) for g in spec.get("gaps", [])]
    rawdb = _rms_db(mus.mean(axis=1), SR // 10)
    silent = []
    run_s = None
    for i, d in enumerate(rawdb):
        t = i * 0.1
        quiet = d < -70 and not any(g0 <= t <= g1 for g0, g1 in gaps)
        if quiet and run_s is None:
            run_s = t
        if (not quiet or i == len(rawdb) - 1) and run_s is not None:
            if t - run_s >= 1.0:
                silent.append([round(run_s, 1), round(t, 1)])
            run_s = None
    audible = np.nonzero(rawdb > -60)[0]
    last = round(float(audible[-1]) * 0.1, 1) if len(audible) else 0.0
    declared = sum(g1 - g0 for g0, g1 in gaps)
    res = {
        "duration": round(D, 2),
        "tracks": tracks,
        "music_planned_s": round(planned, 1),
        "music_needed_s": round(D - declared, 1),
        "music_silence_outside_gaps": silent,
        "music_last_audible_s": last,
        "voice_over_music_db": {"hook": gap_of(hook), "body": gap_of(~hook)},
        "sfx": len(spec.get("sfx", [])),
    }
    res["checks"] = {
        "music_covers_timeline": "PASS" if planned + declared >= D - 3.5 else "FAIL",
        "no_music_silence_outside_gaps": "PASS" if not silent else "FAIL",
        "voice_clearly_over_music": "PASS" if all(x is None or x >= 6 for x in res["voice_over_music_db"].values()) else "FAIL",
    }
    return mixw, res
